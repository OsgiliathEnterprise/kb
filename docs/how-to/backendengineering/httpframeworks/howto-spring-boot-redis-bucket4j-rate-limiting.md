---
title: Distributed Spring Boot Rate Limiting with Redis and Bucket4j
diataxis: How-to Guide
domain: backend-engineering
topic: http-frameworks
source: DEV.to Tech News
source_url: https://dev.to/cratesium/rate-limiting-spring-boot-apis-with-redis-and-bucket4j-across-every-pod-4bho
date: 2026-12-29
keywords:
- knowledge-base
- http-frameworks
- backend-engineering
- how-to
---
# Distributed Spring Boot Rate Limiting with Redis and Bucket4j

Goal: enforce one token-bucket limit across every pod, return actionable `429` responses, and choose an explicit policy when Redis is unavailable.

![Requests sharing bucket state through Redis across multiple pods](spring-boot-redis-bucket4j-rate-limiting.svg)

## 1. Choose shared state, not per-pod memory

An in-memory bucket in each pod multiplies the effective limit by the replica count. Redis-backed Bucket4j state lets pods consume the same bucket atomically. Use a token bucket when bursty clients should be allowed up to a capacity while the average rate is enforced.

Define limits as data, for example:

```java
public enum RatePlan {
    FREE(20, Duration.ofMinutes(1)),
    PRO(600, Duration.ofMinutes(1)),
    PARTNER(1200, Duration.ofMinutes(1));

    // capacity and period; build Bandwidth with refillGreedy(...)
}
```

Multiple limits can protect both a short burst and a longer window.

## 2. Pin the Bucket4j Redis integration

The source uses the Java 17 artifacts `com.bucket4j:bucket4j_jdk17-core` and `com.bucket4j:bucket4j_jdk17-lettuce`. Artifact names and builder APIs changed across Bucket4j 8.x releases; the article deliberately leaves the version as a placeholder. Select a real 8.x release and verify its Redis integration documentation before copying the configuration.

The example configures:

- a dedicated Lettuce `RedisClient` with a **200 ms** timeout;
- `Bucket4jLettuce.casBasedBuilder(...)` for compare-and-swap updates;
- expiration after the bucket could refill fully, preventing stale client keys from accumulating forever.

## 3. Enforce limits before business logic

A servlet filter resolves the API key or trusted client identity, builds the bucket, and calls `tryConsumeAndReturnRemaining(1)`. On rejection it returns:

```http
HTTP/1.1 429 Too Many Request
Retry-After: 3
X-RateLimit-Limit: 20
X-RateLimit-Remaining: 0
Content-Type: application/problem+json
```

Exclude `/actuator` and health endpoints so load balancers do not mark healthy pods unhealthy.

## 4. Decide the Redis failure policy

The example fails open to preserve availability, but logs every fail-open event. For sensitive endpoints such as login, payments, or SMS, fail closed or use a coarse in-memory fallback may be safer. Keep timeouts short, emit metrics, and consider a circuit breaker so every request does not wait through a Redis outage.

## 5. Get the client key and proxy trust right

- API keys suit B2B clients; user IDs suit authenticated actions; IP addresses suit anonymous endpoints.
- `getRemoteAddr()` behind a load balancer identifies the proxy, not the client.
- Do not blindly trust `X-Forwarded-For`; only honor it when your own proxy sets it and configure Spring Boot's `forward-headers-strategy` accordingly.
- Give expensive operations their own tighter buckets.

For broad gateway-level limits, Spring Cloud Gateway's `RequestRateLimiter` is an alternative or complement to service-level filters.

## Checklist

- Shared Redis bucket state across all pods.
- Deliberate client key and trusted proxy configuration.
- Bucket expiration and short Redis timeout.
- `429` plus `Retry-After` and rate-limit headers.
- Explicit fail-open/fail-closed policy per endpoint.
- Health and actuator endpoints excluded.

## Related

- [[howto-implement-annotation-rate-limiting-spring-boot-redis-lua]] — annotation-driven Redis/Lua alternative with Testcontainers.
- [[explanation-429-attribution-provider-vs-own-rate-limit]] — distinguishing provider throttling from your own limiter.

## References

- [Original DEV.to guide](https://dev.to/cratesium/rate-limiting-spring-boot-apis-with-redis-and-bucket4j-across-every-pod-4bho)
- [Bucket4j documentation](https://bucket4j.com/)
