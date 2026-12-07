---
title: 'Attributing a 429: Provider Rate Limit vs Your Own Limiter, Read the Headers
  First'
diataxis: Explanation
domain: backend-engineering
topic: app-server-architecture
source: DEV.to Tech News
source_url: https://dev.to/mobeenahmedgondal/a-provider-429-vs-my-own-rate-limit-reading-the-headers-before-blaming-the-code-mk8
date: '2026-12-07'
keywords:
- knowledge-base
- app-server-architecture
- backend-engineering
- explanations
---
# Attributing a 429: Provider Rate Limit vs Your Own Limiter

When your own site starts returning `429 Too Many Requests`, the reflex is to blame your code. But in any app that proxies an upstream API, **two independent systems can emit 429**, and from a status-code-only log they look identical. A worked example (plain PHP on shared hosting, a video downloader): a file-based counter in `resolve.php` caps each IP at 30 requests/minute, *and* the upstream provider rate-limits by account/API-key quota. A visitor pastes a link, gets an error, the log shows `429` — which half of the system said no?

A `429` is not a diagnosis. It is a clue, and the headers carry the rest of the story. Three checks, in order:

## 1. `Retry-After` — who told you how long to wait?

Upstream providers that rate-limit you **usually send `Retry-After`** (seconds). Your own limiter, written ad hoc inside your code, usually does **not** send it because nobody added it. Header present → the provider is the one saying no. Header absent *and* the body matches the exact wording of your own error string → the block came from your side.

## 2. The header fingerprint — whose headers are these?

A provider response carries the provider's identity: their `Server` header, their own quota headers (`X-RateLimit-Remaining`, `X-RateLimit-Limit`, `X-RateLimit-Reset`), sometimes a request id you can quote to support. Your own 429 is just your script's output — your words, a clean, short header set, **none of that metadata attached**. Enumerate the full response (status + headers + body), not just the status line, before touching code.

## 3. Timing and blast radius — per-IP or per-key?

A self-written limiter typically counts **per IP over a rolling window**: if the same visitor retries a minute later and succeeds, that was probably yours. A provider limit is tied to your **account or API key** and does not care who the visitor is — when *every* visitor fails at once, including you testing from your own phone, that is almost never your per-IP limiter.

## The failure mode this prevents

The canonical wasted afternoon: loosening your own rate limit, convinced it is too strict, while the real cause is a spent free-tier daily quota. Loosening the limiter does nothing except admit more traffic toward a provider that is already refusing it — and now you have *also* weakened your own guard rail. The decision rule:

- **Headers are the provider's** → the problem is upstream. The honest answer to the visitor is "the service is busy"; you wait for the quota window (or raise the plan). Do not edit your limiter.
- **Headers are yours** → the problem is your guard rail, and you can decide whether the limit value is right.

Operationally this argues for three cheap defaults in your own code: emit a distinctive header on your self-generated 429s (e.g. `X-RateLimit-*` of your own plus a limiter-version tag), **do** send `Retry-After` so clients behave, and log the complete upstream response headers for every non-2xx so attribution is a log query, not an archaeology dig.

## Attribution signals

| Signal | Your own limiter | Provider limiter |
| --- | --- | --- |
| `Retry-After` | usually absent (unless you added it) | usually present |
| `X-RateLimit-*`, `Server`, request id | absent | provider's fingerprint present |
| Body wording | your exact error string | provider's JSON/message |
| Blast radius | one IP, resets ~1 min | all visitors at once, tied to key/account quota |

## References

- **DEV.to post (A provider 429 vs my own rate limit):** [https://dev.to/mobeenahmedgondal/a-provider-429-vs-my-own-rate-limit-reading-the-headers-before-blaming-the-code-mk8](https://dev.to/mobeenahmedgondal/a-provider-429-vs-my-own-rate-limit-reading-the-headers-before-blaming-the-code-mk8)
- Related in KB: [[howto-idempotent-job-queue-consumers-at-least-once]] (429→Retry-After in consumer retry policy), [[howto-implement-annotation-rate-limiting-spring-boot-redis-lua]]
