---
title: Why Default OTel Histogram Buckets Turn Seconds-Unit Metrics into a Fake 5-Second
  p99 — and What AI SRE Agents Do With It
diataxis: Explanation
domain: developer-tools-practices
topic: observability
source: DEV.to Tech News
source_url: https://dev.to/ajaydevineni/your-ai-sre-agent-is-only-as-good-as-the-p99-you-feed-it-4969
date: 2026-12-13
keywords:
- knowledge-base
- observability
- developer-tools-practices
- explanations
---
# Why Default OTel Histogram Buckets Turn Seconds-Unit Metrics into a Fake 5-Second p99

An AI SRE agent trusts your telemetry more than you do: a human on-call learns which dashboards lie, an agent takes the number at face value. The failure demonstrated here is not in the agent — it is in the **histogram bucket resolution** underneath the metric the agent reasons over.

![Default vs advised vs exponential histogram buckets](otel-histogram-buckets-ai-sre.svg)

## The bug: milliseconds-designed buckets applied to a seconds metric

OpenTelemetry defines database connection-pool metrics — `db.client.connection.wait_time`, `use_time`, `create_time` — **recorded in seconds**. The semantic conventions give no bucket advice for them, so SDKs fall back to the default explicit bucket boundaries:

```
[0, 5, 10, 25, 50, 75, 100, 250, 500, 750, 1000, 2500, 5000, 7500, 10000]
```

Those defaults were designed for **milliseconds**. Applied to a seconds metric, the first real bucket is `(0, 5]` seconds — and a connection pool almost never waits five seconds. Nearly every sample lands in that single bucket, and `histogram_quantile()` (linear interpolation inside the bucket) reports a p99 of roughly 5 seconds whether the pool is idle or saturated.

## The measurement

The author generated 200,000 synthetic lognormal wait times for three pool states and estimated percentiles the way Prometheus does:

| Pool state (median) | Real p99 | Default buckets | Advised buckets | Exponential (160 buckets) |
|---|---|---|---|---|
| Healthy (0.2 ms) | 1.30 ms | **4,950 ms** | 1.88 ms | 1.30 ms |
| Busy (2 ms) | 20.4 ms | **4,950 ms** | 23.7 ms | 20.5 ms |
| Saturated (40 ms) | 524 ms | **4,950 ms** | 566 ms | 527 ms |

Consequence for an agent asked "is the database the bottleneck?": it queries p99 wait time, sees ~5 s, and answers *yes* — every time. It will page the DB team or recycle the pool during an incident whose real cause is elsewhere.

The experiment is single-file, dependency-free Python: [Ajay150313/otel-histogram-bucket-error](https://github.com/Ajay150313/otel-histogram-bucket-error). Real pool waits are often bimodal (fast path vs queued), which makes wide buckets worse, not better.

## The fixes

**Upstream:** PR [open-telemetry/semantic-conventions#4451](https://github.com/open-telemetry/semantic-conventions/pull/4451) (against issue #4354) adds `ExplicitBucketBoundaries` advice to the three pool histograms — wait time starts at 0.1 ms, use/create time reuse the `db.client.operation.duration` bounds. The metrics are still in development, so it is not a breaking change. (The conventions doc already carries an advisory of `[1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 10000]` for operation duration; Java instrumentation plans to pick this up via `setExplicitBucketBoundariesAdvice` in `DbConnectionPoolMetrics`.)

**Advisory at instrument creation** (tested on Python SDK 1.41.1):

```python
from opentelemetry import metrics

WAIT_TIME_BUCKETS = [0.0001, 0.00025, 0.0005, 0.001, 0.0025, 0.005, 0.01,
                     0.025, 0.05, 0.1, 0.25, 0.5, 1, 2.5, 5, 10]

meter = metrics.get_meter("orders-service")
wait_time = meter.create_histogram(
    "db.client.connection.wait_time",
    unit="s",
    explicit_bucket_boundaries_advisory=WAIT_TIME_BUCKETS,
)
```

**Exponential histograms via a View** (if your backend accepts them) — skip bucket guessing entirely:

```python
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.view import View, ExponentialBucketHistogramAggregation

provider = MeterProvider(
    metric_readers=[reader],
    views=[View(instrument_name="db.client.connection.*",
                aggregation=ExponentialBucketHistogramAggregation())],
)
```

In the experiment, the base2 exponential histogram stayed within **1%** of the true value at every quantile. Even *advised* explicit buckets read 4–45% high at p99, because linear interpolation inside a wide bucket overestimates a long tail — bucket choice matters even when it is "right".

## The rest of the article: three more agent-specific gaps

1. **HTTP 200 is not success anymore.** An agent can answer quickly, with a 200, and still be wrong — availability SLOs stay green while decision quality falls. The author's `agentsre` project tracks four semantic SLIs: **DQR** (drift from behavioral baseline — the leading indicator), **TIE** (tool calls per task — jumps when the agent compensates for a degraded tool; cheapest to add from existing traces, moves first), **HER** (human escalation rate), **AQDD** (approval-queue depth drift — tasks silently piling up behind humans, rarely measured).
2. **Retries were safe. Agent retries are not.** Retrying a ticket-open, node-group scale, or refund after a timeout can do the action twice (the first call usually succeeded; only the response was lost). Every agent-writable action needs an **idempotency key** plus a metric counting blocked duplicates (`DuplicateActionRate` in agentsre).
3. **Autonomy needs a blast radius, not a toggle.** Use a per-action-type ladder — *suggest → act with approval → act within limits (restart one pod, scale 20%) → act and report (tested rollback only)*. Actions move up only while their SLIs stay healthy for a window, and drop automatically. Tying back to the buckets: if the agent's inputs are low resolution, **no action should be above level 2**.

## Action checklist

- List every histogram an agent can query; anything in seconds with default buckets is suspect — fix with advice or exponential aggregation.
- Add at least one semantic SLI next to your availability SLO (start with TIE).
- Idempotency-key every agent write and count blocked duplicates.
- Write down the autonomy level of each agent action — if you cannot, it is level 4 by accident.

See also: [Rolling Out an AI SRE in Four Steps](../../../how-to/developertoolspractices/observability/howto-roll-out-ai-sre-four-steps.md) (complementary: context foundation and maturity ladder; this note covers the telemetry-resolution layer underneath it).

## References

- [Your AI SRE agent is only as good as the p99 you feed it — DEV.to](https://dev.to/ajaydevineni/your-ai-sre-agent-is-only-as-good-as-the-p99-you-feed-it-4969)
- [Histogram-bucket error experiment (Python, Apache-style single file) — GitHub](https://github.com/Ajay150313/otel-histogram-bucket-error)
- [semantic-conventions PR #4451: ExplicitBucketBoundaries advice for connection-pool histograms — GitHub](https://github.com/open-telemetry/semantic-conventions/pull/4451)
- [Semantic conventions for database client metrics — OpenTelemetry docs](https://opentelemetry.io/docs/specs/semconv/database/database-metrics/)
