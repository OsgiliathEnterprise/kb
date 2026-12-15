---
title: 'Debugging Webhook HMAC Signature Failures: Raw Bytes, Encodings, Timestamps,
  Proxies'
diataxis: How-to Guide
domain: security-privacy
topic: web-security
source: DEV.to Tech News
source_url: https://dev.to/netengineerlabcom/why-valid-webhook-hmac-signatures-fail-verification-1clk
date: 2026-12-15
keywords:
- knowledge-base
- web-security
- security-privacy
- how-to
---
# Debugging Webhook HMAC Signature Failures: Raw Bytes, Encodings, Timestamps, Proxies

The signature secret is correct, the provider's test delivery shows `200`, yet your endpoint rejects every webhook with `401 Invalid signature`. HMAC-SHA256 (RFC 2104) is deterministic — identical key bytes and message bytes always produce the same digest — so when verification fails with the right secret, **your server is hashing different bytes or comparing in the wrong encoding**. This note is a systematic checklist of the five failure classes.

![Webhook HMAC failure triage](webhook-hmac-failure-triage.svg)

## 1. Re-serialized JSON changes the signed bytes

The most common culprit is framework middleware. If `express.json()`, FastAPI/Pydantic, or another body parser runs **before** your verification helper and you later hash `JSON.stringify(req.body)`, the bytes no longer match what the provider signed:

- Exact raw bytes `{\n  "event": "invoice.paid",\n  "amount": 100\n}` with secret `whsec_demo_secret` → SHA-256 `aa5c3a4ad5a6979636716dc54b4be0cfd3a50cf68c918a00f8e3517b2a4abde5`
- Compact re-serialized `{"event":"invoice.paid","amount":100}` → `81f4bc859a3714f2a1ad53e60b12697d54e7889e80f0332df63cb9b77dc3bda3`

A trailing newline, a space after a colon, escaped slashes (`\/` vs `/`), Unicode escapes (`\u0026` vs `&`), or reordered keys all produce an unrelated hash. **Capture and hash the raw request body bytes before any JSON parser touches them.**

## 2. Hex vs Base64 and header prefixes

Two endpoints can compute the same 32-byte digest and still fail equality because of output encoding:

- Hex: `aa5c3a4ad5a6979636716dc54b4be0cfd3a50cf68c918a00f8e3517b2a4abde5`
- Base64 (same digest): `qlw6StWml5Y2cW3FS0vgz9OlDPaMkYoA+ONReypKveU=`

Providers often attach an algorithm prefix (`sha256=`) in the header; comparing `"sha256=" + digest` against raw hex guarantees a mismatch, as does case-sensitive comparison against uppercase hex senders. Strip documented prefixes, decode to raw bytes, verify byte length, then compare.

The `RangeError` from Node's `crypto.timingSafeEqual` is a tell-tale: it throws when the two buffers differ in **length**, and a hex SHA-256 digest (64 chars) never matches the base64 form (44 chars). If your logs show that exception rather than a clean rejection, the encoding is wrong, not the key.

### Provider signed-string / header formats (they differ in all three dimensions)

| Provider | Header | Signed string | Digest encoding |
| --- | --- | --- | --- |
| GitHub | `X-Hub-Signature-256: sha256=<hex>` | raw body only | hex |
| Stripe | `Stripe-Signature: t=<ts>,v1=<hex>` | `t.body` joined with `.` | hex |
| Shopify | `X-Shopify-Hmac-SHA256` | raw body only | base64 |
| Standard Webhooks | `webhook-signature: v1 <b64>` (+`webhook-id`, `webhook-timestamp`) | `id.timestamp.body` joined with `.` | base64 |
| Slack | `X-Slack-Signature: v0=<hex>` (+`X-Slack-Request-Timestamp`) | `v0:timestamp:body` joined with `:` | hex |

Concatenating in the wrong order or with the wrong separator breaks the digest even when body, key, and encoding are all right. Also pin the **scheme**: accept only the expected version tag (e.g. Stripe `v1`) and ignore other schemes in the header to prevent downgrade attacks (OWASP).

## 3. Timestamped signed payloads and secret rotation

Many providers sign `<timestamp>.<raw_request_body>` (e.g. Stripe-style `t=1700000000,v1=<hex>`) to block replay attacks. Passing only the body into HMAC will never match `v1`, even with a perfect raw-buffer capture. Verify the provider's exact concatenation rule including separators (`.` or `:`), and reject timestamps outside a tolerance window (e.g. five minutes).

During **secret rotation**, providers emit multiple `v1=` signatures in one header (old secret + new secret). A parser that keeps only the first `v1` or overwrites a map key rejects valid deliveries mid-rotation. Collect all candidate signatures for the active version and accept if **any** matches in constant time.

## 4. Reverse proxies and serverless body quirks

- **Serverless gateways**: AWS API Gateway / Cloud Functions may deliver `event.isBase64Encoded = true` — use `Buffer.from(event.body, "base64")` instead of treating the string as UTF-8.
- **Line-ending normalization**: proxies or test scripts converting `\r\n` → `\n` silently alter the byte stream.
- **Legacy algorithms**: some integrations still sign with HMAC-SHA1 (`X-Hub-Signature`) rather than SHA-256 (`X-Hub-Signature-256`).

## 5. Safe capture and constant-time comparison (Node/Express)

Capture the unparsed buffer via `express.raw()` on the webhook route, or the `verify` callback inside `express.json()` to save `req.rawBody`:

```js
import crypto from "node:crypto";

function verifyHmacHex(rawBuffer, secret, headerHex) {
  const expected = crypto
    .createHmac("sha256", secret)
    .update(rawBuffer)
    .digest();
  const received = Buffer.from(headerHex, "hex");
  if (expected.length !== received.length) return false;
  return crypto.timingSafeEqual(expected, received);
}
```

The length check before `crypto.timingSafeEqual` avoids exceptions on malformed headers; decoding hex into a `Buffer` compares bytes rather than string casing. A valid HMAC proves **authenticity and integrity, not freshness** — pair it with timestamp checks or idempotency tracking on event IDs so replays are rejected.

## 6. Field debugging discipline (offline, not against live traffic)

Every provider retry carries a fresh timestamp and signature, so iterating against live traffic chases a moving target. The tractable procedure:

- **Freeze one fixture.** Capture the raw request buffer to disk plus the complete header set; everything after that is offline analysis on that fixture. Check `byteLength` against `Content-Length` (mismatch ⇒ something rewrote the body in your stack) and `lastBytesHex` for a stray trailing `0a`.
- **Print the whole candidate cross-product at once** — body variants (raw, compact, latin-1 re-encoded) × secret decodings × hex/base64. Exactly one row matching *is* the diagnosis. The latin-1/charset variant explains **intermittent** failures: a sender that signs with a platform-default `String.getBytes()` diverges only on non-ASCII payloads (names, currency symbols).
- **Bisect the signed-string template** against the provider's published test vector (fixed body + secret + expected digest), not live traffic. Templates vary along four axes: version tag, separator (`.`/`:`/`\n`), timestamp position, extra fields (`webhook-id`, method, path).
- **A missing header and a wrong secret both present as `401`.** Log header *names* at the origin to separate them. Silent droppers: nginx drops headers containing underscores unless `underscores_in_headers on`; API Gateway/ALB drop unmapped headers under transformation; CDNs/WAFs forward an allowlist. Replay the fixture straight at the origin with `curl --data-binary @capture.bin --resolve host:443:ORIGIN_IP` — `--data-binary` is mandatory, plain `-d` strips newlines and reproduces the very bug you are chasing.
- **Never log the signature alongside the body** — that pair is a ready-made replay for anyone with log access. Log a SHA-256 fingerprint of the body and the signature's length instead.
- **Multi-tenant trap:** the correct secret may depend on a tenant id; a wrong-tenant secret yields a perfectly formed digest that simply never matches. Log which secret *identifier* was selected (never its value).

Replay defense specifics (OWASP / Stripe): reject authenticated timestamps outside a ~5-minute window and keep the server on NTP (clock drift is fixed with NTP, not by widening the window); then cache authenticated **event IDs** for at least **twice** the tolerance (10 min for a 5-min window), because a delivery timestamped 5 minutes in the future stays acceptable for another 10. Note GitHub's body-only signature authenticates neither timestamp nor `X-GitHub-Delivery` — idempotency must be enforced downstream.

## Checklist

- [ ] Hash raw bytes captured before any body parser
- [ ] Normalize encoding (hex/base64) and strip `sha256=` prefixes before compare
- [ ] Confirm the signed-input format (`body` vs `timestamp.body`) with the provider docs
- [ ] Handle multiple `v1=` signatures during rotation
- [ ] Decode base64-encoded serverless events
- [ ] Constant-time comparison with explicit length check
- [ ] Replay defense: timestamp tolerance window + event-ID idempotency
- [ ] Pin the signature scheme/version tag (downgrade defense); accept any of multiple signatures only during rotation
- [ ] Debug against a frozen fixture, never live retries; never log signature+body pairs

## References

- Original article: [Why Valid Webhook HMAC Signatures Fail Verification](https://dev.to/netengineerlabcom/why-valid-webhook-hmac-signatures-fail-verification-1clk)
- [OWASP Webhook Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Webhook_Security_Cheat_Sheet.html) — signing schemes, rotation, replay-cache sizing
- [Svix FAQ: Why does webhook signature verification fail?](https://www.svix.com/resources/faq/webhook-signature-verification-failed/) — provider header formats, RangeError tell-tale
- RFC 2104: HMAC, Keyed-Hashing for Message Authentication
- Tool: [Webhook Signature Validator](https://devengineerlab.com/tools/webhook-signature-validator) (browser-local Web Crypto checks for SHA-256/SHA-1, hex or base64)
