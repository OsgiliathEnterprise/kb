---
title: Build a Production Streaming LLM API with FastAPI + Ollama (SSE, Concurrency
  Limits, Clean Cancellation)
diataxis: How-to Guide
domain: AI-LLM
topic: Ollama
source: DEV.to Tech News
source_url: https://dev.to/aiengfoundry/building-a-streaming-llm-api-in-python-a-fastapi-ollama-guide-2ddm
date: 2026-12-04
keywords:
- knowledge-base
- Ollama
- AI-LLM
- how-to
---
# Build a Production Streaming LLM API with FastAPI + Ollama (SSE, Concurrency Limits, Clean Cancellation)

Most FastAPI + Ollama tutorials stop at one endpoint that streams tokens to `curl`. A service others depend on needs more: a shared HTTP client, conversation history rules, limits on concurrent generations, clean cancellation, health checks, and a deployment that does not buffer the stream. This note distils a complete guide into the working pattern — plain Python with FastAPI, httpx and Pydantic, model running locally in Ollama (no API key needed to follow along).

![Streaming LLM API request flow](howto-build-streaming-llm-api-fastapi-ollama-sse.svg)

## What the service exposes

| Endpoint | Purpose |
|---|---|
| `POST /v1/chat/stream` | Streams the answer as Server-Sent Events (SSE) |
| `POST /v1/chat` | Full answer as JSON for clients that do not need streaming |
| `GET /health` | Reports whether the model server is reachable (`ok` / `degraded` / `model_unreachable`) |

Project layout:

```
app/
  main.py        # FastAPI app, routes, lifespan
  ollama.py      # client wrapper around Ollama's /api/chat
  schemas.py     # Pydantic request and response models
  settings.py    # configuration from environment variables
```

Dependencies:

```bash
pip install fastapi uvicorn httpx pydantic-settings
ollama pull qwen2.5:7b
```

## Step 1 — Configuration from the environment

Read URLs, model names and limits from environment variables with local-friendly defaults:

```python
# settings.py
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    ollama_url: str = "http://127.0.0.1:11434"
    model: str = "qwen2.5:7b"
    max_concurrent: int = 4
    max_output_tokens: int = 1024
    read_timeout: float = 120.0

settings = Settings()
```

The long read timeout matters: a local model can pause for many seconds while it loads into memory, and a short timeout turns that pause into a failed request.

## Step 2 — Validate input at the edge

```python
# schemas.py
from typing import Literal
from pydantic import BaseModel, Field

class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=8000)

class ChatRequest(BaseModel):
    messages: list[Message] = Field(min_length=1, max_length=30)
    temperature: float = Field(0.2, ge=0, le=1.5)
```

Key decisions: clients **cannot** send a `system` role — the system prompt belongs to the server, so users cannot replace it with their own. Limits on message length and history size also cap cost per request.

## Step 3 — One shared async HTTP client

Creating a new `httpx.AsyncClient` per request wastes connections. Create one at startup with FastAPI's lifespan and close it on shutdown:

```python
# main.py (part 1)
import asyncio, json, time, logging
from contextlib import asynccontextmanager
import httpx
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import StreamingResponse
from .settings import settings
from .schemas import ChatRequest

log = logging.getLogger("llm-api")
SYSTEM = "You are a helpful, concise assistant for developers."

@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.http = httpx.AsyncClient(
        base_url=settings.ollama_url,
        timeout=httpx.Timeout(connect=5, read=settings.read_timeout, write=10, pool=5),
    )
    app.state.slots = asyncio.Semaphore(settings.max_concurrent)
    yield
    await app.state.http.aclose()

app = FastAPI(lifespan=lifespan)
```

## Step 4 — Limit concurrent generations with a clear 503

A single GPU can only generate a few answers at once; fifty simultaneous requests all slow to a crawl. The semaphore allows a fixed number of generations; extra requests wait briefly and then receive a clear 503 instead of hanging:

```python
async def acquire_slot(app, wait_seconds=10):
    try:
        await asyncio.wait_for(app.state.slots.acquire(), timeout=wait_seconds)
    except asyncio.TimeoutError:
        raise HTTPException(503, "Model is busy, please retry shortly")
```

## Step 5 — The streaming generator (the core)

Forwards Ollama's line-by-line output as SSE, stops when the client disconnects, logs usage from the final chunk, and always releases the slot:

```python
def sse(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data)}\n\n"

async def generate(app, request: Request, body: ChatRequest):
    payload = {
        "model": settings.model,
        "messages": [{"role": "system", "content": SYSTEM}]
                    + [m.model_dump() for m in body.messages],
        "stream": True,
        "options": {"temperature": body.temperature,
                    "num_predict": settings.max_output_tokens},
    }
    started = time.perf_counter()
    try:
        async with app.state.http.stream("POST", "/api/chat", json=payload) as r:
            r.raise_for_status()
            async for line in r.aiter_lines():
                if not line:
                    continue
                if await request.is_disconnected():
                    log.info("client disconnected, stopping generation")
                    return
                chunk = json.loads(line)
                if chunk.get("done"):
                    log.info("tokens_in=%s tokens_out=%s seconds=%.2f",
                             chunk.get("prompt_eval_count"), chunk.get("eval_count"),
                             time.perf_counter() - started)
                    yield sse("done", {})
                    return
                yield sse("token", {"text": chunk["message"]["content"]})
    except httpx.HTTPError as e:
        log.warning("model error: %s", e)
        yield sse("error", {"message": "The model is unavailable. Please try again."})
    finally:
        app.state.slots.release()
```

Leaving the `async with` block closes the connection to Ollama, which stops generation on the model side too — that is what saves compute when a user closes the tab.

## Step 6 — Endpoints and health check

```python
@app.post("/v1/chat/stream")
async def chat_stream(body: ChatRequest, request: Request):
    await acquire_slot(app)
    return StreamingResponse(
        generate(app, request, body),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )

@app.get("/health")
async def health():
    try:
        r = await app.state.http.get("/api/tags", timeout=3)
        return {"status": "ok" if r.status_code == 200 else "degraded"}
    except httpx.HTTPError:
        return {"status": "model_unreachable"}
```

The non-streaming `/v1/chat` endpoint is the same request with `"stream": False`, returning `message.content` as JSON.

## Step 7 — Deploy without breaking the stream

The most common production bug: a stream that works locally but arrives all at once in production because something in between buffers it.

- **Nginx:** set `proxy_buffering off;` for the streaming location, or rely on the `X-Accel-Buffering: no` header.
- **Compression middleware:** GZip can hold data until it has enough to compress — exclude `text/event-stream`.
- **Timeouts:** raise the proxy read timeout above your longest generation.
- **Workers:** run Uvicorn with several workers, but each worker has its own semaphore, so the real limit is `workers × max_concurrent`.

In Docker Compose, run Ollama and the API as separate services, point `OLLAMA_URL` at `http://ollama:11434`, and mount a volume for Ollama's model directory so models are not re-downloaded on every restart.

## Conversation history rules

Chat models are stateless: every request must include the conversation so far. In this design the client sends the history, which keeps the server simple and horizontally scalable. Two rules keep it under control:

- **Trim old turns.** Keep the most recent messages that fit within a token budget; drop or summarise older ones.
- **Never trust client history for security.** A client can edit previous `assistant` messages to put words in the model's mouth. If earlier answers grant permissions or contain sensitive data, store history server-side (a small table keyed by conversation ID, or Redis with an expiry) and send only a conversation ID.

## Testing the service

Streaming endpoints need tests that check behaviour, not just final text:

- **Unit tests with a fake model:** replace the Ollama call with an async generator yielding three words with short pauses; assert three `token` events followed by a `done` event.
- **Error tests:** make the fake raise `httpx.ConnectError`; assert the client receives an `error` event rather than a broken connection.
- **Load tests:** open more simultaneous streams than `max_concurrent`; confirm extras receive 503 quickly instead of piling up.
- **Time to first token:** measure it in staging behind your real proxy. If TTFT equals the total response time, buffering is back.

## FAQ notes

- Ollama also serves `/v1/chat/completions` (OpenAI-compatible), so you can use the official OpenAI Python client and switch to a hosted model later by changing the base URL — the streaming and limiting patterns stay the same.
- How many concurrent streams one GPU handles depends on model size, context length and GPU memory: measure it by increasing `max_concurrent` until TTFT or tokens/s degrade beyond what users accept.

## Checklist

- One shared async HTTP client, created in lifespan.
- Server-owned system prompt; clients send only user and assistant messages.
- Input limits on message size and history length.
- Output limit with `num_predict`.
- Concurrency limit with a clear 503 when busy.
- Disconnect detection that stops generation.
- Errors sent as SSE events once streaming has started.
- Usage logged from Ollama's final chunk.
- Proxy buffering disabled in production.

## Related

- [[howto-build-stateful-chatbot-ollama-python]] — stateful chatbot pattern on the same Ollama backend.
- [[explanation-generate-vs-chat-endpoints]] — when to use `/api/generate` vs `/api/chat`.
- [[../../cloud-infrastructure/llm-serving/howto-retry-llm-api-calls-backoff-jitter-fallback]] — retry/fallback layer for LLM API calls.

## References

- [Building a Streaming LLM API in Python: A FastAPI + Ollama Guide — dev.to (AI Engineering Foundry)](https://dev.to/aiengfoundry/building-a-streaming-llm-api-in-python-a-fastapi-ollama-guide-2ddm)
- [Ollama API reference](https://github.com/ollama/ollama/blob/main/docs/api.md)
- [FastAPI lifespan documentation](https://fastapi.tiangolo.com/advanced/events/)
