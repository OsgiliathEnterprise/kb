---
title: Tune HikariCP in Spring Boot by Connection Hold Time and Total Database Load
diataxis: How-to Guide
domain: backend-engineering
topic: app-server-architecture
source: DEV.to Tech News
source_url: https://dev.to/cratesium/your-connection-pool-is-too-big-tuning-hikaricp-in-spring-boot-for-real-traffic-33jd
date: 2026-12-29
keywords:
- knowledge-base
- app-server-architecture
- backend-engineering
- how-to
---
# Tune HikariCP in Spring Boot by Connection Hold Time and Total Database Load

A larger pool is not automatically more throughput. It increases the concurrency sent to a database with finite CPU, memory, locks, and I/O. Size the pool using **maximum replicas × per-instance pool size**, then compare that total with the database's connection limit and required headroom.

## Starting point for pool size

The source cites the HikariCP guideline:

```text
connections = (core_count × 2) + effective_spindle_count
```

Treat it as a starting point for the **whole database**, not a per-pod formula. For example, 50 pods with 50 connections each can create 2,500 database connections. Shrinking each pod's pool, capping autoscaling, or using PgBouncer/a managed proxy may be safer than raising the pool.

## Explicit Spring Boot configuration

```yaml
spring:
  datasource:
    hikari:
      maximum-pool-size: 10
      minimum-idle: 10
      connection-timeout: 3000
      max-lifetime: 1740000
      idle-timeout: 600000
      keepalive-time: 120000
      leak-detection-threshold: 20000
  jpa:
    open-in-view: false
```

The values are illustrative, not universal benchmarks:

- `connection-timeout`: time to wait for a free connection; a few seconds can fail fast instead of holding request threads for the 30-second default.
- `max-lifetime`: retire connections before database, proxy, firewall, or NAT idle timeouts kill them; keep it below those timeouts.
- `keepalive-time`: ping idle connections behind intermediaries; keep it below `max-lifetime`.
- `leak-detection-threshold`: log apparently borrowed connections held too long; choose a value above legitimate slow transactions.
- `minimum-idle = maximum-pool-size`: fixed-size pool to avoid connection churn during spikes.

## Reduce connection hold time

The most common causes are application patterns, not pool size:

- `spring.jpa.open-in-view: true` can keep a JPA session and connection open through response serialization and slow controller work.
- HTTP calls, file uploads, or message publishing inside `@Transactional` hold connections and row locks during remote waits.
- Read-only transactions can reduce Hibernate dirty checking and may help routing to replicas.

Move remote work outside the database transaction and use separate transactional beans for the remaining database steps. Remember that self-invocation inside one bean bypasses the Spring transactional proxy.

## Observe saturation before resizing

With Actuator and Micrometer, watch `hikaricp_connections_active`, `idle`, `pending`, `max`, `timeout_total`, `acquire_seconds`, and `usage_seconds`. A useful starting alert is:

```promql
max by (pool) (hikaricp_connections_pending) > 0
```

High `pending` or `timeout_total` indicates saturation. High `usage_seconds` points to slow queries or connections held too long; increasing the pool then moves the queue into the database.

## References

- [Original DEV.to guide](https://dev.to/cratesium/your-connection-pool-is-too-big-tuning-hikaricp-in-spring-boot-for-real-traffic-33jd)
- Existing KB: Spring datasource configuration properties
- [HikariCP documentation](https://github.com/brettwooldridge/HikariCP)
