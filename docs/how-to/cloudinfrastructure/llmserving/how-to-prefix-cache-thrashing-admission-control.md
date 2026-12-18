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

## Overview
Chen and Song (Soochow University) characterize a failure mode that becomes common as serving shifts from chat to agentic workloads: long, heterogeneous tool-call prompts create **high all-miss streams** that evict shared prefixes from the HBM prefix cache faster than reuse can reload them — a positive-feedback loop ("thrashing") that collapses the hit rate. The paper derives the stability region from a queueing model of cache-state transitions and shows that a simple **load cap at the scheduler** eliminates the failure mode.

## Problem Statement
The HBM-resident prefix cache is the dominant cost lever for agent serving (tool loops, repeated scaffolding prompts). Classical cache studies assume stationary reuse statistics; agentic traffic violates this — bursts of distinct long prompts drive the cache into a regime where hit-rate loss feeds queue growth, which feeds further eviction. Prior work lacked a *characterization* of when this positive feedback destabilizes the system.

## Key Contribution
- Analytical **stability region** via a queueing model of cache-state transitions, validated on vLLM with two agent workloads.
- The stability threshold coincides with the **all-miss system capacity** (arrival rate that saturates the GPU when every request misses).
- **Asymmetric hysteresis**: once thrashing starts, lowering load to the nominal threshold is NOT enough — recovery boundary is barely below threshold.
- An admission-control policy — cap offered load at **1.0026× the all-miss capacity** — keeps queues bounded and hit rates high at steady state.

## Procedure (How-to Protect a Deployment)
1. **Measure the all-miss capacity C** of the deployment: the maximum sustainable request rate when every request misses the prefix cache (send a stream of unique long prompts at max concurrency until saturation).
2. **Measure the agentic all-miss arrival rate λ_am** of the real workload (prompts with no reusable prefix).
3. **Check the danger zone**: if λ_am/C approaches or exceeds 1, thrashing is expected — hit rate will collapse (the paper observes a hit-rate cliff at ~1.115× threshold).
4. **Enable scheduler load-cap admission control**: cap total offered load at ≈ **1.0026×C** (paper's steady-state setting). This bounds queue growth even under persistent all-miss bursts.
5. **Plan recovery margins carefully**: after a thrashing episode, load must drop to ≈ **1.0055×C** or below before the hit rate recovers (two-phase workload result). Budget headroom > ~10% below the collapse point for recovery, not just for avoidance.
6. **Monitor two signals jointly**: prefix-cache hit rate AND queue length. A hit-rate decline with rising queue is the thrashing signature — trigger admission tightening before the cliff.

## Results
- vLLM, two agent workloads: model-predicted stability boundary matches empirical collapse.
- Hit-rate collapse observed at 1.115× the all-miss capacity; recovery boundary at 1.0055× (hysteresis).
- With the 1.0026× load cap: bounded queues, high steady-state hit rate, failure mode eliminated.

## Relevance to Our Domain
Complements our serving-infra line ([[explanation-cp-kv-sharding-context-parallelism]], [[reference-v3a-kv-cache-memory-budget-architecture]]): V3A budgets KV memory statically, this gives the *operational* control-theoretic bound for dynamic agentic traffic. The all-miss capacity as stability threshold is a practical Sizing rule for any agent platform running vLLM-class engines — and the hysteresis result is a warning for auto-scaling policies that react only at the collapse point.

## References
- Paper: https://arxiv.org/abs/2612.29390
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.29390
- Related: explanation-agentic-inference-storage-backed-kv, explanation-cov-eplb-covariance-aware-eplb
