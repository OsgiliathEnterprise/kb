---
title: Running an OpenAI-Compatible Multi-Provider LLM Gateway with FastAPI
diataxis: How-to Guide
domain: AI-LLM
topic: LLM-Infrastructure
source: DEV.to Tech News
source_url: https://dev.to/usamaqadri/free-ai-api-code-build-your-own-llm-gateway-with-fastapi-open-source-4lel
date: 2026-12-03
keywords:
- knowledge-base
- LLM-Infrastructure
- AI-LLM
- how-to
---
# Running an OpenAI-Compatible Multi-Provider LLM Gateway with FastAPI

One single API that talks to many AI providers. The pattern: a small Python (FastAPI) server sits in front of providers (OpenAI, OpenRouter, Groq, or local Ollama) and exposes **one OpenAI-style address** for all of them, plus API-key login, rate limiting, automatic retries, and a live dashboard showing requests, tokens, cost, and speed. The useful property: it runs fully offline with a built-in demo (mock) provider, so the whole pipeline can be tested without any paid API key.

A concrete open-source implementation of this pattern is [nisarahmad78/llm-gateway](https://github.com/nisarahmad78/llm-gateway) (MIT licence; verified on GitHub: ~10 commits as of Oct 2026, Python ≈ 79%). It is a small project — evaluate the code before putting it in front of production traffic.

## Step 1 — Download and run

```sh
git clone https://github.com/nisarahmad78/llm-gateway.git
cd llm-gateway
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --port 8000
```

Endpoints once running:

- Dashboard: `http://localhost:8000/`
- API docs (OpenAPI): `http://localhost:8000/docs`
- Health check: `http://localhost:8000/health`

## Step 2 — Test the API against the mock provider

```sh
curl http://localhost:8000/v1/chat/completions \
  -H "Authorization: Bearer YOUR_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model": "mock-1", "messages": [{"role": "user", "content": "Explain RAG in two sentences."}]}'
```

You get a normal OpenAI-style JSON reply from the demo provider — no external call, no key needed.

## Step 3 — Use it from Python code

Because the surface is OpenAI-compatible, existing client code only changes `base_url`:

```python
from openai import OpenAI

client = OpenAI(base_url="http://localhost:8000/v1", api_key="YOUR_KEY")
reply = client.chat.completions.create(
    model="mock-1",
    messages=[{"role": "user", "content": "Hello, gateway!"}],
)
print(reply.choices[0].message.content)
```

To connect a real model later, put the provider key in `.env` (e.g. `OPENAI_API_KEY`) and request a real model like `gpt-4o-mini` — the rest of the code stays the same. That last property is the point of the gateway pattern: **provider switching is a config change, not a code change**, and rate limiting / retries / cost observability are applied once at the edge instead of in every client.

## Positioning vs. Established Gateways

The `llm-gateway` project is best used to learn the pattern or as a minimal, fully offline edge. Before putting real traffic through it, compare against:

- **LiteLLM AI Gateway** (BerriAI/litellm): the production default for this pattern — one self-hosted OpenAI-compatible endpoint in front of 100+ providers (plus MCP tools and A2A agents). Adds per-user/team/project **virtual keys** with model allowlists, budgets, and rate limits; spend tracking per key/team/user/tag; load balancing, fallbacks, and retries across deployments; guardrails (content filters, PII masking); logging to Langfuse, Datadog, OpenTelemetry, Prometheus; and a browser Admin UI (default port 4000). Deploys via Docker, Helm, or Terraform with Postgres.
- **Ollama's built-in endpoint**: if the goal is only local models, no gateway is needed — Ollama already serves an OpenAI-compatible subset at `http://localhost:11434/v1` (`/v1/chat/completions` and `/v1/responses`; the client requires an API key value but Ollama ignores it). Cloud models are also reachable directly via `https://ollama.com/v1` with an `OLLAMA_API_KEY`.

Rule of thumb: study `llm-gateway` for the architecture, run it offline with the mock provider to validate your client code, and reach for LiteLLM when you need multi-team budgets, key management, and observability.

## References

- [Free AI API Code: Build Your Own LLM Gateway with FastAPI (Open Source) (DEV.to)](https://dev.to/usamaqadri/free-ai-api-code-build-your-own-llm-gateway-with-fastapi-open-source-4lel)
- [nisarahmad78/llm-gateway on GitHub](https://github.com/nisarahmad78/llm-gateway)
- [LiteLLM AI Gateway documentation](https://docs.litellm.ai/docs/simple_proxy)
- [Ollama — OpenAI compatibility](https://docs.ollama.com/api/openai-compatibility)
