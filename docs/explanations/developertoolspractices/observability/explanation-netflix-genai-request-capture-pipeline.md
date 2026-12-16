---
title: 'How Netflix Captures GenAI Request/Response Bodies for Offline Analysis: Envoy
  ext_proc, On-Host to Off-Host Evolution'
diataxis: Explanation
domain: developer-tools-practices
topic: observability
source: Netflix TechBlog
source_url: https://netflixtechblog.com/how-netflix-sees-inside-genai-requests-09a835d6335a
date: 2026-12-16
keywords:
- knowledge-base
- observability
- developer-tools-practices
- explanations
---
# How Netflix Captures GenAI Request/Response Bodies for Offline Analysis: Envoy ext_proc, On-Host to Off-Host Evolution

Latency and status codes don't tell you what a GenAI interaction *contained*. To improve efficiency and quality, Netflix engineers need the actual prompts, conversation history, tool definitions, media, model outputs and tool calls. Netflix built a capture pipeline on its centralized GenAI gateways (Model Gateway + MCP Gateway) with one governing constraint: **if capture is slow, unavailable, or over budget, the model request must still complete**. See diagram: [netflix-genai-capture-pipeline.excalidraw](netflix-genai-capture-pipeline.svg)

## Why the service mesh proxy is the observation point

Netflix's mesh runs **proxyd**, its deployment of Envoy. The proxy layer already yields counts, status codes, latency histograms — but not bodies. Putting capture in the proxy gives **one observation point across gateway APIs and provider formats**: at that layer a chat completion, a native provider call, and a streaming tool response are all just headers, body bytes, and wire events — no per-team logging library, no double parsing by the gateway app. The catch: network proxies normally avoid reading request bodies because buffering costs memory/time proportional to size.

### Payload classes shape everything

- Text-only chat: a few KB
- Long conversation / large tool schemas: hundreds of KB to a few MB
- Image inside JSON: ~20 MB
- Video: beyond 200 MB

Netflix's telemetry destination **DataMesh accepts payloads up to 10 MB** — larger than most text requests, far smaller than valid multimodal traffic. The **valid tail, not the median, sets the architecture**. This also ruled out format-aware processing on the request path (providers put multimodal content in different places; token counting is another variable cost): capture stays **format-agnostic on bytes + transport metadata**, interpretation moves downstream.

**Streaming is not an analytical record**: models respond as server-sent events (SSE fragments); analysts want one record with prompt + completion + tool calls. If fragments pass through unchanged, every consumer re-assembles them, inconsistently.

## Design 1: on-host capture (and its four limits)

Both designs use Envoy's **external processing filter (ext_proc)**, which streams request/response headers and bodies to an external gRPC processor. Capture is **fail-open**: if the processor is unavailable or misses its timeout, Envoy forwards the model request anyway; the processor can also opt per-request into metadata-only.

The first design ran the ext_proc processor beside each gateway node over loopback: bodies below a threshold captured, larger ones metadata-only; records buffered in an embedded disk-backed durable queue, written to a local file, tailed by an OpenTelemetry collector on the same host, exported to DataMesh, landed in **Apache Iceberg** tables.

Limits exposed in operation:

1. Capture, batching and file I/O **competed with serving traffic** on the gateway host.
2. The crash-safe queue survived processor restarts but **lost unread data if the host disappeared** or the collector fell behind.
3. Each SSE event became a separate row → every consumer rebuilt interactions.
4. Bodies over the DataMesh limit couldn't be retained through the path.

## Design 2: off-host data logging cluster

The gateway side stays deliberately thin: a small local processor speaks to Envoy over loopback with a short timeout, frames **one request/response exchange including the full streaming lifecycle**, and forwards it through the mesh (proxyd handles discovery, LB, connection rotation, mTLS). A **dedicated data logging cluster** takes all work that grows with payload size:

- **Reassembling interactions** — accumulate SSE deltas into one logical record; provider-aware parsers normalize into **OpenTelemetry GenAI semantic conventions** so analysis works across providers; unparseable/new formats keep raw content so parser coverage can improve without data gaps.
- **Process-wide memory budget** — admission governed by a single byte budget, not per-stream caps: many moderately sized concurrent streams can exhaust a node even when no single request looks dangerous.
- **Durability + large content** — records grouped into short-lived in-memory segments, flushed to object storage as a **write-ahead log**. Bodies over the inline threshold are stored separately and represented by a **URI content part** (an OTel-conventions part type for externally stored message content); usage data, trace context and metadata stay in the event, so consumers see one consistent event model wherever content lives.
- **Content as a separate security boundary** — prompts/responses can contain source code, tool arguments, internal documents, so they aren't treated as ordinary telemetry: bodies can be omitted by route or size; auth/API-key/cookie/identity headers are filtered before storage; stored content is encrypted, scoped to the logging app, and **expires after 90 days**. Non-sensitive aspects go to global observability stores for correlation with client-side GenAI traces.
- **Event to table** — the batcher measures serialized bytes and cuts batches below DataMesh's hard limit; DataMesh streams into Iceberg; scheduled workflows do provider-specific parsing, enrichment and ownership joins — all outside the serving path.

## Lessons

- **Design for the largest request you intend to keep** — supporting >10 MB bodies later meant changing buffering, storage path and event schema together.
- **Trace every handoff where data can be lost** — a local disk queue isn't durable against host loss; the cluster writes to durable storage instead.
- **Budget memory across all concurrent requests** — aggregate pressure, not per-request caps.
- **Keep records consistent when content moves elsewhere** — inline vs URI content part in the same OTel GenAI event.

Bottom line: treat GenAI request capture as **a data pipeline of its own**, not another application log.

## Context from the OpenTelemetry GenAI conventions

Netflix's record model aligns with the [OTel GenAI semantic conventions](https://github.com/open-telemetry/semantic-conventions-genai): the `gen_ai.client.inference.operation.details` event carries opt-in `gen_ai.input.messages` / `gen_ai.output.messages` / `gen_ai.system_instructions` / `gen_ai.tool.definitions` attributes (flagged as likely containing PII/sensitive data), alongside metadata like `gen_ai.usage.input_tokens`, `gen_ai.response.finish_reasons` and `gen_ai.conversation.id`. Content capture is opt-in by design (e.g. VS Code's agent monitoring gates it behind `OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT`) — mirroring Netflix's "content is a separate security boundary" stance.

## Related in this KB

- [[explanation-opentelemetry-ga]] — OTel core GA scope
- [[howto-fix-context-propagation-grpc-rest]] — context propagation through proxies/clients
- [[explanation-otel-histogram-buckets-ai-sre-p99]] — GenAI latency histograms and their pitfalls
- [[explanation-harness-matters-agentic-root-cause-analysis]] — what agents do with captured traces

## References

- Netflix TechBlog: [How Netflix Sees Inside GenAI Requests](https://netflixtechblog.com/how-netflix-sees-inside-genai-requests-09a835d6335a)
- Netflix TechBlog: [Zero-Configuration Service Mesh with On-Demand Cluster Discovery](https://netflixtechblog.com/zero-configuration-service-mesh-with-on-demand-cluster-discovery-ac6483b52a51)
- Envoy external processing filter reference: [ext_proc filter docs](https://www.envoyproxy.io/docs/envoy/latest/configuration/http/http_filters/ext_proc_filter)
- OpenTelemetry GenAI semantic conventions: [semantic-conventions-genai repository](https://github.com/open-telemetry/semantic-conventions-genai)
- GenAI events (capture of input/output messages): [gen-ai-events.md in semantic-conventions](https://github.com/open-telemetry/semantic-conventions/tree/main/docs/gen-ai/gen-ai-events.md)
