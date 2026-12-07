---
title: How to Make LangGraph Node Failures Debuggable — What the Task Stream and Checkpoints
  Actually Record
diataxis: How-to Guide
domain: ai-machine-learning
topic: agent-architecture
source: DEV.to Tech News
source_url: https://dev.to/priyansh_singhal_5975e7d3/what-your-langgraph-logs-miss-when-a-node-fails-3l97
date: 2026-12-07
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- how-to
---
# How to Make LangGraph Node Failures Debuggable — What the Task Stream and Checkpoints Actually Record

When a LangGraph run dies, the default log usually tells you the same thing twice: *a node started, a node stopped, an exception was raised*. It almost never tells you **what the node was given**. This note is based on a controlled experiment (LangGraph 1.2.12 + checkpoint 4.2.0, Python 3.14.7, no LLM involved) that broke a three-node graph two different ways and checked what each run actually recorded.

## The test setup

A three-node graph: `fetch` → `parse` → `write`, with an in-memory checkpointer so saved steps can be read after the run. Two failure scenarios: (1) a transient `TimeoutError` that a retry policy should absorb, and (2) a fetch that returns an HTML error page where JSON is expected.

```python
import json
from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import RetryPolicy

class State(TypedDict, total=False):
    raw: str
    parsed: dict
    result: str

def fetch(state):
    return {"raw": '{"id": 7, "items": [1, 2, 3]}'}

def parse(state):
    return {"parsed": json.loads(state["raw"])}

def write(state):
    return {"result": f"wrote {len(state['parsed']['items'])} items"}

graph = StateGraph(State)
graph.add_node("fetch", fetch, retry_policy=RetryPolicy(max_attempts=3, retry_on=TimeoutError))
graph.add_node("parse", parse)
graph.add_node("write", write)
graph.add_edge(START, "fetch")
graph.add_edge("fetch", "parse")
graph.add_edge("parse", "write")
graph.add_edge("write", END)
app = graph.compile(checkpointer=InMemorySaver())

config = {"configurable": {"thread_id": "run-1"}}
for event in app.stream({}, config, stream_mode="tasks", version="v2"):
    print(event["type"], event["data"].get("name"))
```

## What each run actually recorded

| Scenario | Checkpoints saved | Task stream showed | The gap |
| --- | --- | --- | --- |
| Clean run | 5 (input, one per node, end) | start + finish for all three nodes | baseline — nothing surprising |
| Transient timeout (retry succeeded) | same 5 as clean run | **one** start and **one** finish for `fetch` | the retry left no trace in the stream; only a counter inside the node proved fetch ran twice |
| Bad input (`<html>` where JSON expected) | 3, then raised `JSONDecodeError` in `parse` | `parse`'s *start* event carried the bad payload — but **no error or finish event** for parse | the exception came out of the stream call itself; a logger that only records finishes/error events misses it entirely |

Two structural findings:

1. **The task stream does not report retries.** A retry that succeeds is invisible in `tasks` mode. LangGraph's own retry code writes one line through its logger at INFO level (`langgraph.pregel._retry`, "Retrying task fetch ... (attempt 1)") — so the record exists *outside* the stream, but only if you enable that logger.
2. **The failure reached user code as an exception from `app.stream()`, not as a stream event.** The bad payload was visible in exactly two places: the start event for `parse`, and the checkpoint saved just before the failure (step 1, next node `parse`, state holding the raw `<html>error page</html>` string). A print statement that records only task names throws both away.

![Diagram 1 — howto-langgraph-node-failure-observability](howto-langgraph-node-failure-observability-excalidraw-1.svg)

## Procedure: what to log before it fails

Each item below maps to something the default print-based approach threw away or could not see.

1. **Capture retry attempts.** Either count them inside the node (a simple counter) or enable LangGraph's retry logger at INFO so each retry is recorded with its exception (`langgraph.pregel._retry`).
2. **Record the input each node received** — or at least its size and a hash. The checkpoint held the HTML payload here, but a checkpoint only exists if you persisted one; without persistence, node-level logs are your only evidence.
3. **Put the thread ID and checkpoint step on every log line**, so any log entry can be joined to the saved state in the checkpointer.
4. **Log the exception together with the payload that caused it**, at the exact boundary where parsing happens — not just "node failed".

### Cost caveat (do this deliberately)

Items 2 and 4 have a privacy cost: checkpoints store full state, and logs containing raw payloads can leak whatever the payload contains. The safe default is **log size + hash by default; keep full payloads only for nodes that actually failed, with redaction before anything leaves the process**.

## What LangGraph ≥1.2 now gives you natively (verified 2026-12-07)

The gap this note describes — retries invisible in the task stream, no first-class failure
evidence — has since been closed (at least partially) by three fault-tolerance primitives
built into LangGraph ≥ 1.2 (per-node timeouts and error handlers require `langgraph>=1.2`;
verified against the official fault-tolerance docs and the LangChain blog post of
2026-06-04):

1. **`runtime.execution_info` replaces the manual retry counter.** Every node can take a
   `Runtime` parameter; `runtime.execution_info.node_attempt` is the 1-indexed attempt
   number (works even without a retry policy, defaulting to 1), alongside
   `thread_id`, `run_id`, `checkpoint_id`, `task_id`, and `node_first_attempt_time`.
   That is exactly the "record the attempt number" procedure item — now official API,
   no in-node counter hack needed, and the IDs give you the thread/step correlation
   the note recommends putting on every log line.
2. **`RetryPolicy` defaults are narrower than they look.** `retry_on` defaults to
   `default_retry_on`, which retries *anything except* programming-bug classes
   (`ValueError`, `TypeError`, `RuntimeError`, `OSError`, …) and retries only 5xx from
   `requests`/`httpx`; `NodeTimeoutError` is retryable by default. Extend it via a
   callable that calls `default_retry_on(exc)` — do not replace the predicate wholesale
   or you silently stop retrying transient errors.
3. **`TimeoutPolicy` caps a single attempt** — `run_timeout` (hard wall-clock) and
   `idle_timeout` (max time *without progress*, refreshed by channel writes, streamed
   chunks, child-task/callback events; or explicitly via `runtime.heartbeat()` with
   `refresh_on="heartbeat"`). A timeout raises `NodeTimeoutError`, which flows into the
   retry policy. Caveat: **timeouts are async-only** — a sync node with `timeout=` is
   rejected at compile time.
4. **`error_handler` runs only after retries are exhausted**, receiving a `NodeError`
   (failing node name + exception). The transition is *atomic*: the failed node's
   `ERROR` write and the handler's scheduling commit in the same superstep, so a crash
   mid-handler resumes the handler, not the original node. Handlers can't have their
   own handlers (no recursion); one per node max; a raising handler propagates as if
   the node had none. This is the natural home for cleanup, alerting, dead-letter
   writes, and Saga-style compensation (pair with `set_node_defaults` for graph-wide
   defaults — not inherited by subgraphs).
5. **Retries are still at-least-once for side effects.** A retry re-runs the whole node
   function; checkpoints only commit at super-step boundaries, so graph writes from the
   failed attempt are discarded but external side effects (payments, emails) are not.
   Idempotency keys must be **derived from already-durable state** (or persisted in a
   separate preceding node) — a key generated inside the failing node is lost with it
   and the retry mints a new one. Treat a missing acknowledgement as *unknown*, not
   *not-done*: query the provider before compensating.
6. **Graceful shutdown via `RunControl`.** `control.request_drain("sigterm")` from a
   signal handler stops the run at the next super-step boundary and raises
   `GraphDrained` with a saved, resumable checkpoint (`invoke(None, config)` to resume).
   Drain never preempts a running node or an in-flight retry loop; nodes can read
   `runtime.drain_requested` to skip expensive work early. This fixes the
   "restart-loses-everything" failure mode behind scenario tables like the one above.

Operational note: retries still emit no `tasks`-stream event at 1.2 — the
`langgraph.pregel._retry` INFO logger and LangSmith traces (`RetryAttempt` records with
attempt number, delay, exception type; auto-traced with `LANGCHAIN_TRACING_V2=true`)
remain the retry visibility channels.

## When this is enough — and when it isn't

- Enough for: explaining *why* a specific run failed (input → exception chain reconstructable from checkpoint + boundary logs), and detecting retry storms via attempt counters.
- Not enough for: estimating how often failures happen in production (one run per scenario shows the mechanism, not the frequency) — you still need aggregate metrics on node failure rates, retry counts, and give-up rates across threads.

## Key takeaways

- The task stream is a *lifecycle* view, not an *evidence* view: it hides successful retries and delivers hard failures as exceptions rather than events.
- Checkpoints are the durable evidence store — but only if you actually persist them (in-memory savers vanish with the process).
- Design your logging around "what would I need to explain this failure without re-running it": input identity, attempt count, thread/step correlation, and exception-with-payload at the parse boundary.

## Related notes

- `ai-machine-learning/agent-architecture/howto-build-effectively-once-agent-workflows.md`
- `system-design/Observability/*` — general observability patterns for distributed systems

## References

- [What Your LangGraph Logs Miss When a Node Fails (DEV.to)](https://dev.to/priyansh_singhal_5975e7d3/what-your-langgraph-logs-miss-when-a-node-fails-3l97)
- [LangGraph documentation — streaming and checkpointing](https://langchain-ai.github.io/langgraph/)
- [LangChain docs — Fault tolerance (Retries, Timeouts, Error handlers, ≥1.2)](https://docs.langchain.com/oss/python/langgraph/fault-tolerance)
- [LangChain blog — Fault Tolerance in LangGraph: Retries, Timeouts and Error Handlers (2026-06-04)](https://www.langchain.com/blog/fault-tolerance-in-langgraph)
