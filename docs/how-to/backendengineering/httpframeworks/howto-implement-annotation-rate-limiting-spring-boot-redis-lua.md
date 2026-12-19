---
title: Implement Annotation-Driven Rate Limiting in Spring Boot with Redis, Lua and
  Testcontainers
diataxis: How-to Guide
domain: backend-engineering
topic: http-frameworks
source: DEV.to Tech News
source_url: https://dev.to/ketan_sbage_7a5db1655f20/building-a-rate-limiting-starter-for-spring-boot-with-redis-lua-and-testcontainers-401h
date: 2026-12-19
keywords:
- knowledge-base
- http-frameworks
- backend-engineering
- how-to
---
# Implement Annotation-Driven Rate Limiting in Spring Boot with Redis, Lua and Testcontainers

Goal: protect a Spring Boot endpoint with **one annotation** (`@RateLimit`) backed by an
atomic Redis counter, with a tested failure policy for when Redis is down. Based on the
open-source `ratelimit-spring-boot-starter` write-up, which is a clean reference
architecture for this pattern.

## 1. The API you want

```java
@RateLimit(key = "#userId", limit = 100, window = "1m")
@GetMapping("/orders")
public List<Order> orders(@RequestParam String userId) { ... }
```

Over the limit → `429 Too Many Requests` with a `Retry-After` header (clients and
proxies understand both — don't invent a custom status).

## 2. Architecture: AOP aspect + pluggable limiter

- An **AOP aspect** intercepts `@RateLimit`-annotated methods.
- The key is resolved with **SpEL** (`#userId` binds the method parameter) — per-user,
  per-IP or per-tenant keys come free this way.
- The aspect calls a `RateLimiter` interface with two implementations:
  - **Redis**: a single **Lua script** increments the counter *and* sets its expiry
    atomically. One round trip per request, and — crucially — **no race between
    `INCR` and `EXPIRE`** (if the process dies between the two commands on a bare
    key, you get a counter that never expires and blocks the user forever).
  - **In-memory**: thread-safe fixed-window counter for single-instance apps and as
    a fallback.

## 3. Decide the failure policy before you need it

A rate limiter that takes your API down is worse than no limiter. Make the
behaviour when Redis is unreachable a config choice, not an accident:

```yaml
ratelimit:
  on-failure: fail-open   # fail-open | fail-closed | fallback-to-memory
```

- `fail-open` (default): allow traffic — availability over strictness.
- `fail-closed`: reject — for endpoints where over-traffic is worse than outage.
- `fallback-to-memory`: degrade to per-instance counters (limit becomes per-node).

**Operational trap from the article:** keep Redis client timeouts short, or a dead
Redis makes *every* request slow (waiting on connection timeouts) before the
fallback even applies.

## 4. Test the Lua script against a real Redis

The Lua script is the heart of the library, so unit mocks don't prove it. The author
used **Testcontainers** to run a real Redis in the test and included a concurrency
test: **500 parallel calls allowed exactly 100 times**. That single test catches both
the INCR/EXPIRE race and any non-atomic read-modify-write. Copy that test shape for
any limiter you write.

## 5. Know the cost

k6, 50 concurrent users, app + Redis on one laptop (i7-8750H, 16 GB):

| Endpoint | req/s | p95 | p99 |
| --- | --- | --- | --- |
| No limit | ~20,200 | 5.79 ms | 10.86 ms |
| `@RateLimit` (Redis) | ~10,800 | 7.50 ms | 11.97 ms |

≈2 ms average overhead — one Redis round trip. Treat as relative numbers (single
machine), but they show the limiter is not free: roughly halves throughput on this
setup.

## 6. Known limitations (fixed-window design)

- **Fixed window** → burst at window edges (limit × 2 across a boundary is
  possible); a sliding window is an open issue
  ([issue #6](https://github.com/ketanbage282/ratelimit-spring-boot-starter/issues/6),
  labelled good-first-issue — along with in-memory eviction and a global filter).
  If you need sliding-window semantics today, see
  [`jacidProgrammer/ratelimit-spring-boot-starter`](https://github.com/jacidProgrammer/ratelimit-spring-boot-starter),
  which ships a `sliding-window-log` algorithm via YAML policy config.
- In-memory limiter has no eviction (unbounded key map).
- No global servlet filter — only method-level interception.

## 7. Try it

```bash
docker compose up --build
curl -i "http://localhost:8080/hello?userId=ketan"
```

## 8. Takeaways for your own starter

- One atomic Lua script instead of `INCR`+`EXPIRE` pipelining removes the TTL race.
- Make the failure mode a **configuration decision** (`fail-open`/`fail-closed`/`fallback`), never a hardcoded behavior.
- Verify limiter semantics under concurrency with Testcontainers, not mocks.

## Related

- `tutorial-fastify-request-lifecycle-hooks.md` — same interception idea in Node
  (hook pipeline vs AOP aspect).
- `../app-server-architecture/explanation-api-works-locally-fails-production.md` —
  config/failure-policy gaps are a top local-vs-prod failure cause.

## References

- [Building a rate limiting starter for Spring Boot with Redis, Lua and Testcontainers (DEV.to)](https://dev.to/ketan_sbage_7a5db1655f20/building-a-rate-limiting-starter-for-spring-boot-with-redis-lua-and-testcontainers-401h)
- [ratelimit-spring-boot-starter on GitHub](https://github.com/ketanbage282/ratelimit-spring-boot-starter)

## Diagram

![Rate limiting request flow](howto-implement-annotation-rate-limiting-spring-boot-redis-lua.svg)

Flow: request → AOP aspect → SpEL key → Redis Lua (atomic INCR+EXPIRE) → allow/429,
with the `on-failure` fallback paths when Redis is down.
