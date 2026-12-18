---
title: Prefix-Cache Thrashing in LLM Agent Serving — Stability Limits and Admission
  Control Runbook
diataxis: How-to Guide
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: Prefix-Cache Thrashing: Stability Limits and Admission Control in
  LLM Agent Serving (arXiv:2612.29390)'
source_url: https://arxiv.org/abs/2612.29390
date: 2026-12-18
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- how-to
---
# Prefix-Cache Thrashing — Keeping the KV Prefix Cache Alive Under Agentic Load

*Editorial note (2026-12-18): quantitative claims below were re-grounded against the arXiv v1 text after an audit found earlier figures unverified.*

## Overview
Valse, Samani and Jannesari characterize a failure mode that becomes common as serving shifts from chat to agentic workloads: multi-turn agents resend growing contexts each turn, relying on GPU prefix caches to skip redundant prefill. Above the engine's **all-miss (cache-disabled) throughput**, steady-state service *requires* high hit rates — but agentic bursts drive the cache into a thrashing regime where hits nearly vanish. They prove the stability threshold from a queueing model and show that simple **scheduler-level caps** eliminate the failure mode.

## Problem Statement
The HBM-resident prefix cache is the dominant cost lever for agent serving (tool loops, repeated scaffolding prompts). Above the all-miss rate, a 1-minute surge of 200 sessions on SGLang and vLLM under FCFS triggered **persistent KV-cache thrashing almost devoid of hits to run end** (30/30 initial 7B/8B runs; 8/8 on a 48 GB A40), multiplying median session latency by at least **20.8–35.4×** and uncached prefill tokens by **9.5–25.9×**. Spreading the same 200 sessions over 10 or 30 minutes still collapsed throughput on A100 and A40; on a 4-GPU TP4 32B setup, all 8 surge runs lost hits.

## Key Contribution
- FCFS/LRU queueing proof: the **stability threshold equals the all-miss capacity, regardless of hit cost** — below it follow-ups hit; above it hits cease and queues grow linearly.
- Fine post-surge cuts on SGLang localize the **received-load recovery boundary to 1.0055× the all-miss rate** ([0.9709, 1.0371]), matching 1.019 from measured deep-queue speed.
- Mitigation menu: bounding concurrent sessions prevents thrashing via **lossless queuing (30/30 runs)** or shedding; a **mid-overload pausing cap** restored hits across A100, A40 and 4/4 TP4 32B runs; under processor sharing, a **pool-sized non-pausing cap n\*** eliminates collapse at all rates.
- Multi-replica result: **load-aware escape routing is counterproductive** — it cascaded a 400-session surge to all 4 A100 replicas (3/3), inflating median latency 13.7× and uncached prefill 7.8×, while per-replica caps kept hits cluster-wide (3/3).

## Procedure (How-to Protect a Deployment)
1. **Measure the all-miss capacity C** of the deployment: sustained request rate with the prefix cache disabled (cache-off benchmark at max concurrency).
2. **Compare offered load λ against C.** The paper's theory is binary: at FCFS, λ > C means hits cease and queues grow linearly — burst spreading (1 min → 10–30 min) does NOT save you if sustained load still exceeds C.
3. **Cap concurrency at the scheduler**: bound concurrent sessions so excess arrives via lossless queuing or shedding. This was sufficient to prevent thrashing in 30/30 runs.
4. **If already in overload, pause admission** (mid-overload pausing cap) to let the drain clear trapped private-suffix load and restore hits; a pool-sized non-pausing cap n\* (processor-sharing regime) prevents collapse at any rate.
5. **Do not enable overload escape routing to peer replicas** without per-replica caps — it spreads thrashing cluster-wide. Budget headroom per replica instead.
6. **Plan recovery margins**: after a thrashing episode, received load must drop to ≈1.0055×C (CI [0.9709, 1.0371]) before the hit rate recovers; post-surge cuts recovered at 0.80·λ_ref but never at 1.15·λ_ref. Auto-scalers that only react at the collapse point will oscillate.
7. **Monitor two signals jointly**: prefix-cache hit rate AND queue length. Declining hits + linearly growing queue is the thrashing signature — tighten admission before hit rate collapses.

## Relevance to Our Domain
Complements our serving-infra line ([[explanation-cp-kv-sharding-context-parallelism]], [[reference-v3a-kv-cache-memory-budget-architecture]]): V3A budgets KV memory statically, this gives the *operational* control-theoretic bound for dynamic agentic traffic on SGLang/vLLM-class engines. The all-miss capacity as the single stability number is a practical sizing rule; the anti-pattern (escape routing) is a warning for multi-replica auto-scaling policies.

## References
- Paper: https://arxiv.org/abs/2612.29390
- Related: explanation-agentic-inference-storage-backed-kv, explanation-cov-eplb-covariance-aware-eplb
