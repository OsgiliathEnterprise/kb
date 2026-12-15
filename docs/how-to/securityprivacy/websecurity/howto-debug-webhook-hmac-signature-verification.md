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

## Checklist

- [ ] Hash raw bytes captured before any body parser
- [ ] Normalize encoding (hex/base64) and strip `sha256=` prefixes before compare
- [ ] Confirm the signed-input format (`body` vs `timestamp.body`) with the provider docs
- [ ] Handle multiple `v1=` signatures during rotation
- [ ] Decode base64-encoded serverless events
- [ ] Constant-time comparison with explicit length check
- [ ] Replay defense: timestamp tolerance window + event-ID idempotency

## References

- Original article: [Why Valid Webhook HMAC Signatures Fail Verification](https://dev.to/netengineerlabcom/why-valid-webhook-hmac-signatures-fail-verification-1clk)
- RFC 2104: HMAC, Keyed-Hashing for Message Authentication
- Tool: [Webhook Signature Validator](https://devengineerlab.com/tools/webhook-signature-validator) (browser-local Web Crypto checks for SHA-256/SHA-1, hex or base64)
