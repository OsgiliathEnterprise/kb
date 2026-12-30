---
title: 'Spring Boot Redis Caching: TTLs, JSON DTOs, and Stampede Prevention'
diataxis: How-to Guide
domain: backend-engineering
topic: app-server-architecture
source: DEV.to Tech News
source_url: https://dev.to/cratesium/your-product-api-will-melt-at-9-pm-on-sale-night-redis-caching-in-spring-boot-3o1n
date: 2026-12-29
keywords:
- knowledge-base
- app-server-architecture
- backend-engineering
- how-to
---
# Spring Boot Redis Caching: TTLs, JSON DTOs, and Stampede Prevention

A shared Redis cache can protect the database across pods, but caching introduces stale-data, expiry, serialization, and failure-mode decisions. Every cache needs an explicit TTL and a key that includes every dimension that changes the response.

## Configure safe defaults

Enable caching and configure `RedisCacheConfiguration` with:

- a default TTL, with per-cache overrides such as products 30 minutes, prices 30 seconds, and categories 6 hours;
- `disableCachingNullValues()` unless negative caching is deliberately designed;
- a readable key prefix;
- `StringRedisSerializer` for keys and `GenericJackson2JsonRedisSerializer` for values instead of opaque JDK serialization.

Cache DTOs, not JPA entities; entities can pull lazy proxies and Hibernate internals into the serialized value.

## Read and write paths

```java
@Cacheable(cacheNames = "products", key = "#id")
public ProductDto getProduct(Long id) { ... }

@CachePut(cacheNames = "products", key = "#result.id")
public ProductDto updateProduct(Long id, UpdateProductRequest request) { ... }

@CacheEvict(cacheNames = "products", key = "#id")
public void deleteProduct(Long id) { ... }
```

When in doubt, evict rather than writing a value from a transaction that may not commit. Include user, currency, and locale in the key when responses vary by them. Calls from the same bean bypass Spring's caching proxy; move the cached method to another bean or call it through the injected service.

## Prevent stampedes and synchronized expiry

When a hot key expires, many requests can miss simultaneously. `@Cacheable(..., sync = true)` lets only one thread per application instance compute the value while others wait. It does not provide a cluster-wide single-flight lock: with 12 pods, up to 12 database computations can still occur.

Since Spring Data Redis 3.2, a TTL function can add random jitter per entry. For example, add 0–300 seconds to a 30-minute TTL so popular products do not all expire together. This spreads database load but does not replace single-flight or distributed coordination for critical keys.

For cache penetration through nonexistent IDs, validate IDs, use a short-lived negative marker, or add a cheap existence check/Bloom filter plus rate limiting.

## Handle Redis failure and observe hit ratio

A custom `CacheErrorHandler` can log cache get/put failures and fall through to the source method, preventing a Redis outage from becoming an API outage. Enable cache statistics and expose cache metrics through Actuator/Micrometer; investigate a persistently low hit ratio rather than treating an illustrative “95%+” target as a guarantee.

## Checklist

- Explicit TTL matched to data-change frequency, with jitter for hot keys.
- JSON serialization and DTOs rather than entities.
- Complete cache keys and correct proxy-visible method calls.
- `sync = true` where per-instance single-flight is useful.
- Cache error fallback and hit-ratio/miss metrics.
- A deliberate negative-cache and invalid-ID policy.

## Related

- [[explanation-cache-stampede-thundering-herd-prevention]] — general cache-stampede concepts.
- [[howto-exact-match-prompt-caching-single-flight]] — per-instance single-flight for exact-match caching.

## References

- [Original DEV.to guide](https://dev.to/cratesium/your-product-api-will-melt-at-9-pm-on-sale-night-redis-caching-in-spring-boot-3o1n)
- [Spring Data Redis cache documentation](https://docs.spring.io/spring-data/redis/reference/cache.html)
