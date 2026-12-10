---
title: Expose MongoDB Connection Pool Metrics in Spring Boot with Micrometer and Prometheus
diataxis: How-to Guide
domain: programming
topic: databases
source: DEV.to Tech News
source_url: https://dev.to/ankit_sood_66861d56d8e42a/is-your-mongodb-connection-pool-lying-to-you-enabling-client-side-metrics-in-spring-boot-4694
date: 2026-12-10
keywords:
- knowledge-base
- databases
- programming
- how-to
---
# Expose MongoDB Connection Pool Metrics in Spring Boot with Micrometer and Prometheus

**The failure mode this prevents:** API latency spikes, database dashboard is green, no exceptions — just slow. Then the logs show:

```
com.mongodb.MongoTimeoutException:
Timed out after 120000 ms while waiting for a connection to server db-host:27017.
```

The `120000 ms` is the pool's `maxWaitTime` (driver default). The database was fine — the **client-side connection pool** was exhausted, and server-side metrics cannot see it. Only the client knows how long it waited for a connection, how many connections are checked out, and command latency including network. Verified against Spring Boot 3.5.16, Micrometer 1.15, Mongo Java driver 5.5 (older drivers also had `MongoWaitQueueFullException`; the 5.x driver does not).

## Step 1: Serve Prometheus metrics from Spring Boot

Add dependencies (versions come from Spring Boot's dependency management):

```xml
<dependency>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-actuator</artifactId>
</dependency>
<dependency>
    <groupId>io.micrometer</groupId>
    <artifactId>micrometer-registry-prometheus</artifactId>
    <scope>runtime</scope>
</dependency>
```

Expose the endpoints in `application.properties`:

```properties
management.endpoints.web.exposure.include=health,info,prometheus,metrics
```

Verify: `curl http://localhost:8080/actuator/prometheus | head -20` should show `jvm_memory_used_bytes` etc.

> **Security note:** `/actuator/prometheus` can leak internal details. In production put it on a separate management port (`management.server.port=9090`) or behind network/auth layers. Never expose it to the internet.

Point Prometheus at it (`prometheus.yml`; on Kubernetes use pod annotations or a `ServiceMonitor` instead of `static_configs`):

```yaml
scrape_configs:
  - job_name: 'my-spring-app'
    metrics_path: '/actuator/prometheus'
    scrape_interval: 15s
    static_configs:
      - targets: ['localhost:8080']
```

## Step 2: Attach the MongoDB driver listeners

Which case you are in depends on how your `MongoClient` is created.

**Case A — Spring Boot's auto-configured client.** Boot registers Micrometer's MongoDB listeners automatically when Actuator and a `MeterRegistry` are present. Check `http://localhost:8080/actuator/metrics` for `mongodb.driver.*`. If missing, make sure they were not disabled (both default `true`; property names can differ across Boot majors):

```properties
management.metrics.mongo.command.enabled=true
management.metrics.mongo.connectionpool.enabled=true
```

**Case B — you build your own `MongoClient`** (common once you tune timeouts, read preferences or retry behaviour). A hand-built client **bypasses Boot's auto-configuration**, so the listeners never attach — you get zero metrics and zero errors. The fix is two listeners:

| Listener | What it records |
| --- | --- |
| `MongoMetricsCommandListener` | Latency and count per command (`find`, `insert`, `update`, ...) |
| `MongoMetricsConnectionPoolListener` | Pool size, checked-out connections, wait queue |

```java
@Configuration
public class MongoConfig extends AbstractMongoClientConfiguration {

    private final MeterRegistry meterRegistry;

    @Value("${spring.data.mongodb.uri}")
    private String mongoUri;

    @Value("${spring.data.mongodb.database}")
    private String databaseName;

    public MongoConfig(MeterRegistry meterRegistry) {
        this.meterRegistry = meterRegistry;
    }

    @Override
    protected void configureClientSettings(MongoClientSettings.Builder builder) {
        builder
            .applyConnectionString(new ConnectionString(mongoUri))
            .readConcern(ReadConcern.MAJORITY)
            .writeConcern(WriteConcern.W1.withWTimeout(20, TimeUnit.SECONDS))
            .readPreference(ReadPreference.secondaryPreferred())
            .retryReads(true)
            .retryWrites(false)
            // The two lines that matter:
            .addCommandListener(new MongoMetricsCommandListener(meterRegistry))
            .applyToConnectionPoolSettings(pool -> pool
                .maxWaitTime(1, TimeUnit.SECONDS)
                .addConnectionPoolListener(new MongoMetricsConnectionPoolListener(meterRegistry)));
    }

    @Override
    protected String getDatabaseName() {
        return databaseName;
    }
}
```

Note the `maxWaitTime(1, TimeUnit.SECONDS)`: the driver default of 120 s means pool exhaustion looks like a 2-minute hang before the exception. Fail fast instead.

## Step 3: The metrics you get and how to read them

Metric series:

- `mongodb.driver.commands` — per-command latency and counts
- `mongodb.driver.pool.size` — connections in the pool
- `mongodb.driver.pool.checkedout` — connections currently in use
- `mongodb.driver.pool.waitqueuesize` — threads waiting for a connection
- `mongodb.driver.pool.checkoutfailed` — checkouts that gave up waiting

| Symptom | Likely meaning |
| --- | --- |
| `checkedout` pinned at `size`, `waitqueuesize` > 0 | Pool too small, or connections held too long (slow queries, or holding a connection during unrelated work) |
| `checkoutfailed` increasing | Callers giving up waiting — the `MongoTimeoutException` above |
| Command latency up, pool healthy | Database or network is slow, not your pool |
| `pool.size` constantly bouncing | Idle-timeout settings or load patterns churning connections |
| Sudden `FAILED` commands | Check auth, failovers, throttling (429s on Cosmos), timeouts |

Alert on the **wait queue** and **failed checkouts**; graph pool usage and command latency. Client-side metrics tell you within one glance whether to blame the pool, the network, or the database.

### Gotchas from the author's sample app

- In `/actuator/prometheus`, dots become underscores and timers get suffixes: `mongodb_driver_commands_seconds_count{command="find",database="demo",status="SUCCESS",...}`, `mongodb_driver_pool_checkoutfailed_total{...}`. Exact tag names vary slightly by Micrometer version.
- Pool gauges exist from startup (at 0), but `mongodb.driver.commands` **only appears after the first command** — no traffic, no timer.
- A failed command gets its own series with `status="FAILED"`; commands that don't target a collection get `collection="unknown"`.
- **Don't register the listeners twice.** Boot only attaches its own listeners to the client it builds, but adding the same listener twice yourself **double-counts** (the author measured one insert showing as a count of 2). Keep one source of truth.
- Enabling histogram buckets (`compile(...)` percentiles-histogram) multiplies cardinality: one insert + one find produced **138 extra bucket series** in the sample, multiplied by collections × server addresses × pods. Turn it on deliberately.

### PromQL worth alerting on

```promql
# Threads stuck waiting for a connection (the 3am incident, pre-exception):
max_over_time(mongodb_driver_pool_waitqueuesize[5m]) > 0

# Average command latency per command:
sum by (command) (rate(mongodb_driver_commands_seconds_sum[5m]))
  / sum by (command) (rate(mongodb_driver_commands_seconds_count[5m]))

# Command error rate:
sum(rate(mongodb_driver_commands_seconds_count{status="FAILED"}[5m]))
  / sum(rate(mongodb_driver_commands_seconds_count[5m]))
```

**Cosmos DB extra:** `LastRequestStatistics` via a custom command (`mongoTemplate.executeCommand(new Document("getLastRequestStatistics", 1))`) exposes RU consumption per query — Cosmos-specific, not available on vanilla MongoDB. Debug logs: `logging.level.org.mongodb.driver=DEBUG` (chatty, use temporarily).

## Checklist

1. Add Actuator + `micrometer-registry-prometheus`, expose `/actuator/prometheus`.
2. Boot-managed client → check `/actuator/metrics`; metrics may already be there.
3. Hand-built `MongoClient` → add `MongoMetricsCommandListener` + `MongoMetricsConnectionPoolListener`. **This is the step people miss** — nothing fails when it's absent.
4. Alert on wait queue and failed checkouts; set a sane `maxWaitTime`.

## References

- [Is Your MongoDB Connection Pool Lying to You? Enabling Client-Side Metrics in Spring Boot — DEV.to](https://dev.to/ankit_sood_66861d56d8e42a/is-your-mongodb-connection-pool-lying-to-you-enabling-client-side-metrics-in-spring-boot-4694)
- [Sample repo (db-observability-demo)](https://github.com/ankit-sood/dev-articles/tree/main/db-observability-demo)
- [Micrometer MongoDB binders — io.micrometer.core.instrument.binder.mongodb](https://micrometer.io/docs)
