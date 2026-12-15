---
title: 'W3C traceparent Injection Timing: Same Trace, Wrong Parent in Agent Job Handoffs'
diataxis: Explanation
domain: cloud-infrastructure
topic: distributed-tracing
source: DEV.to Tech News
source_url: https://dev.to/0012303/opentelemetry-for-document-agents-same-trace-wrong-parent-4jo2
date: 2026-12-15
keywords:
- knowledge-base
- distributed-tracing
- cloud-infrastructure
- explanations
---
# W3C traceparent Injection Timing: Same Trace, Wrong Parent in Agent Job Handoffs

A worker process can join the **correct trace** while attaching to the **wrong parent span** — and presence-based tests will never notice. This note explains the failure mode using a document-agent handoff (producer builds a JSON job envelope, a fresh Python process normalizes the document) reproduced with `opentelemetry-api/sdk 1.39.1` and an in-memory exporter.

## Why it happens

A W3C `00` version `traceparent` header carries `version`, `trace-id`, **`parent-id`** and `trace-flags` ([W3C Trace Context §3.2.2](https://www.w3.org/TR/trace-context/#traceparent-header-field-values)). The trace ID identifies the trace; the **parent ID identifies the operation on the sending side**. OpenTelemetry serializes both at injection time from *whatever span is current when `inject()` runs*, and reconstructs the context at extraction.

The bug is easy to write when the job envelope is built in one function and the send span is opened in another: the envelope already contains a plausible `traceparent` before the dispatch span exists. Injecting **before** opening `send_document` bakes the *agent* span's ID into the parent field. Opening a span later does not modify an already-populated carrier string. Tests that check header presence pass; worker lookup by trace ID passes. Only comparing the worker span's **parent ID** against the intended dispatch span ID reveals it.

![traceparent injection timing](diagram-traceparent-injection.svg)

## The four-case audit matrix

| When the producer writes the header | Worker's trace ID matches `send_document` | Worker's actual parent |
| --- | --- | --- |
| Header omitted | No | None (new root) |
| Before opening `send_document` | **Yes** | `document_agent` ← wrong parent |
| Inside `send_document` | Yes | `send_document` ← correct |
| Header set to literal `invalid` | No | None (new root) |

Two extra controls: injecting the header captured from a *sibling* `send_document` span yields the right trace with a sibling's parent ID, and a content change keeps rows correct while the parent stays right — proving `same_trace` and `right_parent` are independent assertions. A naive "trace IDs match" check is a **false green** in 2 of 4 connected cases.

## Minimal reproduction (Python, offline)

```bash
python3 -m venv .venv
.venv/bin/python -m pip install opentelemetry-api==1.39.1 opentelemetry-sdk==1.39.1 opentelemetry-semantic-conventions==0.60b1
.venv/bin/python -I document_trace_audit.py
```

Key mechanics of the audit fixture:

- Producer asserts the exact header strings: `early["traceparent"] == f"00-{trace_id_hex}-{agent_span_id:016x}-01"` vs `on_send["traceparent"] == f"00-{trace_id_hex}-{send_span_id:016x}-01"` — the **only** field differing between them is the parent ID.
- Worker extracts into a **fresh `Context()`** so a missing/rejected header deterministically starts a root: `propagator.extract(message["headers"], context=Context())`.
- The subprocess boundary (JSON envelope over stdin) forces context to travel through the message.
- Acceptance contract per job: `accepted = same_trace and right_parent and right_rows` — only the inject-at-dispatch case passes.

## Rules to adopt

1. **Inject as late as possible** — call `propagator.inject(carrier)` while the dispatch span is current, ideally inside it, immediately before the handoff (queue publish, subprocess spawn, HTTP send).
2. **Never inject into a dict that may already hold a carrier key** — or verify the parent field after injection.
3. **Test handoffs by comparing both IDs on finished spans** (trace ID *and* parent ID against the specific dispatch span), never header presence or trace-ID-only lookups.
4. A child span may legitimately start after the producer span ends — it gets its context from the message, not live in-process context.

This matters doubly for agent pipelines, where "most of the work happens out of sight" across process and queue boundaries: when several sends share one trace, the parent ID is the only record of *which dispatch* caused a given worker run.

## Related notes

- `explanation-distributed-tracing-definitions-data-model.md` — span/trace data model
- `howto-fix-context-propagation-grpc-rest.md` — carrier propagation over gRPC/REST

## References

- [OpenTelemetry for Document Agents: Same Trace, Wrong Parent — DEV.to](https://dev.to/0012303/opentelemetry-for-document-agents-same-trace-wrong-parent-4jo2) (original article)
- [W3C Trace Context, traceparent field values](https://www.w3.org/TR/trace-context/#traceparent-header-field-values)
- [OpenTelemetry context propagation concepts](https://opentelemetry.io/docs/concepts/context-propagation/#custom-context-propagation)
- [LangChain: Building Persistent Agents](https://www.langchain.com/blog/building-persistent-agents)
