---
title: 'Unified Multimodal AI API Architecture: Async Tasks, Compatibility Routes,
  and Live Schemas'
diataxis: Explanation
domain: api-design
topic: long-running-operations
source: DEV.to Tech News
source_url: https://dev.to/spicyapi_ai/designing-a-unified-ai-api-async-media-tasks-compatibility-routes-and-live-schemas-4kn7
date: 2026-12-28
keywords:
- knowledge-base
- long-running-operations
- api-design
- explanations
---
# Unified Multimodal AI API Architecture: Async Tasks, Compatibility Routes, and Live Schemas

The source article describes SpicyAPI, a multi-provider AI gateway that unifies image, video, audio, and text models behind one API key and one USD balance. Official documentation fetched on 2026-12-28 confirms the main design ideas: asynchronous media jobs, provider-compatible text endpoints, and a live model catalog whose JSON Schemas define request inputs. No live API calls were made.

## Why separate execution planes?

Text generation usually returns in milliseconds or seconds and can use synchronous HTTP or SSE. Image editing and video/audio generation can take from seconds to minutes. Holding one HTTP connection open for a long render creates CDN idle-timeout, worker-thread, disconnect, and double-retry risks. The article therefore splits the API into two planes:

| Plane | Examples | Recovery model |
| --- | --- | --- |
| Native asynchronous jobs | `POST /api/v1/jobs/createTask`, `recordInfo`, polling, webhooks | Return `202 Accepted` with a persistent task ID and deadline; collect the result later |
| Provider-compatible routes | OpenAI `/v1/chat/completions`, `/v1/responses`, `/v1/videos`; Anthropic `/v1/messages`; Gemini `/v1beta/models/{model}:generateContent` | Preserve existing SDK request shapes while sharing the same account, key, and billing ledger |

The important design consequence is that a long-running operation is a persistent, addressable remote resource, not an ephemeral promise in the calling process.

## Task and billing lifecycle

The native task lifecycle described by the source and docs is:

1. Validate the model and input against the live schema.
2. Atomically create the task and reserve the estimated USD hold.
3. Return `202 Accepted` with a `job_...` identifier and `deadlineAt`.
4. Collect the result by polling or a signed webhook.
5. Read `settled === true` and `cost` before treating the charge as final. Failed or expired tasks normally release the full hold; the docs disclose limited model-specific refusal exceptions.

Monetary values are decimal strings such as `"0.008"`, not binary floating-point values. A quote or estimate is not a settlement. The article also describes idempotency with `Idempotency-Key`, temporary signed download URLs of roughly 20 minutes, and separate retention periods for uploaded media, generated artifacts, and prompts. Those retention values are source-reported and should be checked against the current retention documentation before relying on them operationally.

## Schema-first model selection

The authenticated catalog is the runtime source of truth for callable models:

```bash
curl "https://api.spicyapi.ai/api/v1/models?includeSchema=1&includeExamples=1" \
  -H "Authorization: Bearer $SPICY_API_KEY"
```

A client should select an item with `enabled: true` and `available: true`, then use its exact `model` ID and server-validated `examples[0].input`. The `inputSchema` is JSON Schema 2020-12. Unknown input fields are rejected before funds are held, according to the source article. The docs also say the catalog can be cached for up to 60 seconds, but only in a private per-account cache; account-specific prices must not be placed behind a shared public CDN cache.

A public, keyless catalog is available at `GET /console/v1/catalog/models?locale=en&strict=1` for discovery, but it is not a substitute for the authenticated callable catalog.

## Compatibility example

The article shows a drop-in OpenAI SDK configuration:

```typescript
const openai = new OpenAI({
  apiKey: process.env.SPICY_API_KEY,
  baseURL: "https://api.spicyapi.ai/v1",
});

const completion = await openai.chat.completions.create({
  model: "MODEL_ID_FROM_CATALOG",
  messages: [{ role: "user", content: "Summarize pull versus push webhooks." }],
});
```

The model placeholder must be replaced with an exact ID from the live catalog. Compatibility routes simplify SDK migration, but they do not eliminate the need for idempotency, spend caps, timeout handling, and settlement checks.

![Architecture of unified multimodal API execution planes](explanation-unified-multimodal-api-architecture.svg)

## Related notes

- [Pre-flight quotes without double-charging retries](../../../how-to/apidesign/requestdeduplication/howto-preflight-quote-with-idempotency.md)
- Why long-running operations must be persistent remote resources

## References

- [Original DEV.to article: Designing a Unified AI API](https://dev.to/spicyapi_ai/designing-a-unified-ai-api-async-media-tasks-compatibility-routes-and-live-schemas-4kn7)
- [SpicyAPI official architecture overview](https://docs.spicyapi.ai/docs/overview)
- [SpicyAPI official model catalog and schemas](https://docs.spicyapi.ai/docs/models)
- [SpicyAPI official asynchronous tasks documentation](https://docs.spicyapi.ai/docs/tasks)
- [SpicyAPI official billing documentation](https://docs.spicyapi.ai/docs/billing)
