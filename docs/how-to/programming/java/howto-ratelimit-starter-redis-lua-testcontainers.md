---
title: 'Building a Rate-Limiting Spring Boot Starter: AOP + SpEL, Atomic Redis Lua,
  and Testcontainers'
diataxis: How-to Guide
domain: programming
topic: java
source: DEV.to Tech News
source_url: https://dev.to/ketan_sbage_7a5db1655f20/building-a-rate-limiting-starter-for-spring-boot-with-redis-lua-and-testcontainers-401h
date: 2026-12-08
keywords:
- knowledge-base
- java
- programming
- how-to
---
# Building a Rate-Limiting Spring Boot Starter: AOP + SpEL, Atomic Redis Lua, and Testcontainers

Walkthrough of `ratelimit-spring-boot-starter` (open source, JitPack): rate limiting as **one annotation**, with an atomic Redis backend, a graceful degradation policy, and concurrency tests against a real Redis via Testcontainers.

## Target API

```java
@RateLimit(key = "#userId", limit = 100, window = "1m")
@GetMapping("/orders")
public List<Order> orders(@RequestParam String userId) { ... }
```

Over the limit the client gets **`429 Too Many Requests` with a `Retry-After` header**.

## Architecture

1. An **AOP aspect** intercepts annotated methods.
2. The `key` expression is resolved with **SpEL** (so limits can be per-user, per-tenant, ...).
3. The aspect calls a `RateLimiter` interface with two implementations:
   - **Redis**: a single **Lua script** that increments the counter and sets the expiry **atomically** — one round trip per request and no race between `INCR` and `EXPIRE` (the classic non-atomic bug where a crash between the two calls leaves a key with no TTL).
   - **In-memory**: thread-safe fixed-window counter for single-instance apps and as fallback.

## Failure policy when Redis is down

A rate limiter that takes your API down is worse than no limiter:

```yaml
ratelimit:
  on-failure: fail-open   # fail-open | fail-closed | fallback-to-memory
```

- `fail-open` (default): requests proceed if Redis is unreachable.
- `fail-closed`: reject everything (only when overshoot is worse than outage).
- `fallback-to-memory`: degrade to per-instance limiting.
- **Gotcha:** keep Redis client timeouts short, or a dead Redis makes every request slow *before* the fallback kicks in.

## Testing the Lua script for real

The Lua script is the heart of the library, so it is tested against a **real Redis started by Testcontainers**, including a concurrency test: **500 parallel calls must be allowed exactly 100 times** — this is what catches atomicity bugs that unit mocks cannot see.

## Measured overhead (k6, 50 concurrent users, app + Redis on one laptop)

| Endpoint | req/s | p95 | p99 |
| --- | --- | --- | --- |
| No limit | ~20,200 | 5.79 ms | 10.86 ms |
| `@RateLimit` (Redis) | ~10,800 | 7.50 ms | 11.97 ms |

≈2 ms average overhead = one Redis round trip. Single-machine numbers — treat as relative.

## Limitations (open issues)

- **Fixed window** algorithm → bursts around window edges are possible (2× limit across an edge). Sliding window is an open issue.
- In-memory limiter has no eviction yet.
- No global filter (annotation-only coverage).

## Try it

```bash
docker compose up --build
curl -i "http://localhost:8080/hello?userId=ketan"
```

Repository: [ketanbage282/ratelimit-spring-boot-starter](https://github.com/ketanbage282/ratelimit-spring-boot-starter) (Maven/Gradle via JitPack).

## Takeaways for your own starter

- One atomic Lua script instead of `INCR`+`EXPIRE` pipelining removes the TTL race.
- Make the failure mode a **configuration decision** (`fail-open`/`fail-closed`/`fallback`), never a hardcoded behavior.
- Verify limiter semantics under concurrency with Testcontainers, not mocks.

## References

- [Building a rate limiting starter for Spring Boot with Redis, Lua and Testcontainers (DEV.to, Dec 2026)](https://dev.to/ketan_sbage_7a5db1655f20/building-a-rate-limiting-starter-for-spring-boot-with-redis-lua-and-testcontainers-401h)
- [Project repository (GitHub)](https://github.com/ketanbage282/ratelimit-spring-boot-starter)
