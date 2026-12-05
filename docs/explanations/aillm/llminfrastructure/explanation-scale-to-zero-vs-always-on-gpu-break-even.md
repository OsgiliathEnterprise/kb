---
title: Serverless or Always-On GPUs? The Break-Even Math for LLM Inference
diataxis: Explanation
domain: AI-LLM
topic: LLM-Infrastructure
source: DZone AI/ML
source_url: https://dzone.com/articles/llm-inference-gpu-costs
date: 2026-12-05
keywords:
- knowledge-base
- LLM-Infrastructure
- AI-LLM
- explanations
---
# Serverless or Always-On GPUs? The Break-Even Math for LLM Inference

Deciding between serverless scale-to-zero and always-on GPUs for LLM inference is a trade between idle-cost savings and cold-start latency. The trap: the cheapest configuration often waits on startup for *most* requests, and tightening that wait eats the entire saving. This note captures the decision framework, the break-even formula, and the simulation numbers that show why interactive endpoints usually lose with scale-to-zero.

## The setup (illustrative inputs)

- One GPU worker, 864 requests/day (one per minute), 2-second service time
- Scale-to-zero rate: $3/hour; always-on discount: 21% → 24 × $3 × 0.79 = **$56.88/day**
- Fixed startup time: 91 seconds (billed, and the time-to-ready)

## What the simulation shows

| Requests/day | Idle timeout | Billed share of day | Startup-wait share | Scale-to-zero $/day | Always-on $/day |
| --- | --- | --- | --- | --- | --- |
| 864 | 5 s | 50.0% | **95.1%** | $36.00 | $56.88 |
| 864 | 100 s | 73.2% | 52.0% | $52.67 | $56.88 |
| 864 | 600 s | 99.7% | 0.7% | $71.79 | $56.88 |
| 2,000 | 5 s | 70.8% | 91.8% | $50.96 | $56.88 |
| 2,000 | 120 s | 94.9% | 16.3% | $68.33 | $56.88 |
| 2,000 | 300 s | 99.9% | 0.4% | $71.89 | $56.88 |

The 5-second-timeout row looks like a 37% saving — until you see that **95.1% of arrivals wait for startup**. The crossover at 864 req/day is around a 130-second idle timeout; past it, scale-to-zero costs *more* than always-on without earning the discount.

## The break-even formula

Under steady Poisson traffic:

- Scale-to-zero cost = `24 × p × b`, where `p` is the hourly rate and `b` is the billed fraction of the day
- Always-on cost = `24 × p × (1 − d)`, where `d` is the always-on discount
- **Break-even: `b < 1 − d`** — equivalently, in the long run for steady Poisson traffic, `c > d`, where `c` is the share of requests that *trigger* a startup

The author validated this identity across 24 simulation cases (service times 0.5/2 s, startups 5/91 s, timeouts 5/60 s, volumes 300/864/2,000 req/day): billed share and one-minus-trigger-share differed by less than 1.5 percentage points.

## The wait allowance changes everything

Let `w` be the share of requests that *wait* for startup (the triggering request plus everyone arriving before readiness), and `ε` your startup-wait allowance (e.g. 5% for a p95 target). A cheaper config must satisfy **both** `b < 1 − d` **and** `w ≤ ε`. Since `w ≥ c` for positive startup time, `ε > d` is necessary but not sufficient — check both per traffic period.

| Requests/day | Wait allowance | Estimated idle timeout | Billed share of day |
| --- | --- | --- | --- |
| 864 | 5% | 369 s | **97.7%** |
| 864 | 1% | 544 s | **99.6%** |
| 2,000 | 5% | 175 s | 98.5% |
| 2,000 | 1% | 251 s | 99.7% |

At latency-friendly allowances the worker is billed for ~98–100% of the day at the *full* scale-to-zero rate — so always-on at 79% of that rate wins in every case. Allowing half the arrivals to wait still saves a little (≈$53.52/day at ~106 s timeout for 864 req/day); tightening to 40% crosses above always-on.

## Startup duration is the killer variable

| Startup | Idle timeout | Startup-wait share | Scale-to-zero $/day | Always-on $/day |
| --- | --- | --- | --- | --- |
| 45 s | 100 s | 45.8% | $49.84 | $56.88 |
| 91 s | 100 s | 52.0% | $52.67 | $56.88 |
| 324 s | 5 s | 97.0% | $55.74 | $56.88 |
| 324 s | 100 s | 70.8% | $60.42 | $56.88 |

Longer cold starts leave less room to save: at a 324-second startup, even the aggressive 5-second timeout barely undercuts always-on, and any latency-friendly timeout loses.

## Practical guidance

- **Interactive endpoints** (users waiting on responses): keep the worker running; the discount wins once waits are constrained.
- **Batch / can-wait workloads**: scale-to-zero is clearly cheaper.
- **Hybrid day/night**: price each period separately — e.g. always-on during business hours, a longer idle timeout overnight where the full schedule still saves after prewarming and transition costs (the source's hybrid estimate undercuts all-day always-on for a 1500-req/day workload with quiet nights).
- **Check your provider's billing model**: image-pull charges, minimum billing increments, whether startup time is billed, and contract commitments that keep paying after you downsize. The math above covers usage rates only.

These are simulated results, not a production benchmark — re-run the framework with your own quote, real traffic shape (the source includes a Python simulator over hourly periods), and measured end-to-end latency before committing to a p95/p99 claim.

## References

- [DZone: Serverless or Always-On GPUs? The Break-Even Math for LLM Inference](https://dzone.com/articles/llm-inference-gpu-costs) — original source
- Related KB notes: [LLM inference parallelism: compute vs communication tradeoffs](explanation-llm-inference-parallelism-compute-communication-tradeoffs.md), [FairInference token-latency fairness in LLM serving](explanation-fairinference-token-latency-fairness-llm-serving.md)
