---
title: How to Use a Pre-flight Quote Without Double-Charging a Retry
diataxis: How-to Guide
domain: api-design
topic: request-deduplication
source: DEV.to Tech News
source_url: https://dev.to/spicyapi_ai/pre-run-usd-quoting-for-ai-media-apis-locking-costs-before-execution-mib
date: 2026-12-28
keywords:
- knowledge-base
- request-deduplication
- api-design
- how-to
---
# How to Use a Pre-flight Quote Without Double-Charging a Retry

A pre-flight quote answers “what would this exact request cost?” without creating a task or reserving funds. It is different from both task acceptance and final settlement. The source article describes this idea for SpicyAPI; the official API documentation fetched for this note supplies the current endpoint and field names.

## Procedure

1. Save the exact request you intend to submit, including `model`, `input`, and optional `callBackUrl`. Use a model and input fields from the live catalog rather than copying a generic example.
2. Request a quote:

```bash
curl https://api.spicyapi.ai/api/v1/jobs/quote \
  -H "Authorization: Bearer $SPICY_API_KEY" \
  -H "Content-Type: application/json" \
  --data-binary @request.json
```

   The response contains `quoteId`, `estimatedCost`, `maxCharge`, `currency`, `quantity`, `unit`, and `expiresAt`. Amounts are decimal strings in USD. The official page says a quote is free, valid for five minutes, tied to the account and API key, and tied to the exact request.
3. Within that window, submit the unchanged request to `createTask`, adding `quoteId` and setting `expectedCost` to the quoted `estimatedCost`. Also send a fresh `Idempotency-Key` header:

```json
{
  "model": "MODEL_ID_FROM_CATALOG",
  "input": { "prompt": "A cinematic night portrait" },
  "quoteId": "QUOTE_ID_FROM_RESPONSE",
  "expectedCost": "0.008"
}
```

```bash
curl https://api.spicyapi.ai/api/v1/jobs/createTask \
  -H "Authorization: Bearer $SPICY_API_KEY" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: $SPICY_IDEMPOTENCY_KEY" \
  --data-binary @submit.json
```

   Creation is the billable step and returns `202 Accepted`. A quote does not replace the idempotency key.
4. If the connection drops after submission, resend the original request with the original key and API key. Do not generate a fresh key for the same work. An accepted request remains recoverable after quote expiry; expiry gates initial acceptance, not an already accepted task.
5. Treat `40901` as a quote/request mismatch: changed input, another API key, expired quote, changed price, or a different `expectedCost`. Quote and confirm again rather than removing the price fields. For final billing, read `recordInfo.settled` and `cost`; an estimate is not a settlement.

## Source-version warning

The article's example paths such as `/v1/quotes` and `/v1/media/jobs`, and its response-field examples, should not be copied blindly. The current native documentation uses `/api/v1/jobs/quote` and `/api/v1/jobs/createTask`, with `estimatedCost` in the quote response and `expectedCost` in the creation request. Compatibility endpoints have different behavior and do not accept every quote field.

No live API call was made because no credentials were used.

[Excalidraw diagram: quote, accepted task, and settlement](howto-preflight-quote-with-idempotency.svg)

## Related notes

- [Idempotency Keys and the Double-Charge Trap](../../../explanations/apidesign/requestdeduplication/explanation-idempotency-keys-double-charge-trap.md)
- Implement the request-deduplication algorithm

## References

- [Pre-Run USD Quoting for AI Media APIs (DEV.to, original article)](https://dev.to/spicyapi_ai/pre-run-usd-quoting-for-ai-media-apis-locking-costs-before-execution-mib)
- [SpicyAPI official pre-flight quotes and compatibility](https://docs.spicyapi.ai/docs/quotes-and-compatibility)
- [SpicyAPI official idempotency documentation](https://docs.spicyapi.ai/docs/idempotency)
