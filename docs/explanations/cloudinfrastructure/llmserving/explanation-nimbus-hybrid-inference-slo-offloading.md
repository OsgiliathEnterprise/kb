---
title: 'Hybrid Inference: Serving LLMs on Local GPUs with SLO-Aware Remote Offloading'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: Hybrid Inference: Serving LLMs on Local GPUs with SLO-Aware Remote
  Offloading (arXiv:2612.26123)'
source_url: https://arxiv.org/abs/2612.26123
date: 2026-12-18
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# Hybrid Inference: Serving LLMs on Local GPUs with SLO-Aware Remote Offloading (Nimbus)

## Overview

Nimbus addresses a practical serving economics question that many agent platforms now face: you own local GPUs running open-weight models, but traffic spikes saturate them. Instead of choosing between "all local" (cheap but tail-latency blowups under load) and "always offload to an API provider" (fast but expensive), Nimbus frames serving as the **hybrid inference problem** — decide *when* and *what* to offload so local hardware stays saturated, cost stays low, and latency SLOs hold. The system is deployed in production.

## Problem Statement

Local inference is economical at steady state but fixed capacity becomes a bottleneck during spikes: requests queue, tail latency explodes, SLOs break. Existing routers/offloading work either optimizes cost or latency, not the joint constraint; and no production-grade policy answers the scheduling question under explicit SLO guarantees. The authors prove the joint decision problem is **NP-hard**, which justifies a learned/predictive approach over exact optimization.

## How Nimbus Works

- **Calibrated timing model**: predicts, per request, whether local capacity can meet the SLO if served locally. Offload only when the answer is no — the mirror image of naive policies.
- **Two strawman baselines** formalize the failure modes: *Eager* (offload aggressively on any queueing signal — burns money) and *Lazy* (hold locally until late — breaks SLOs).
- The router keeps local GPUs saturated: idle local cycles are never wasted on requests that could have waited, and remote spend is confined to genuine SLO-risk moments.

## Results

| Comparison | SLO violations | Remote cost |
|---|---|---|
| All-local baseline | 50.3% of requests | — |
| **Nimbus** | **0.23%** | **−87.3%** vs always-offload |
| Best strawman (Eager) | — | Nimbus: **−55.3%** cost, **5.4×** fewer SLO violations |

Production deployment numbers: **7.5×** fewer SLO violations after rollout; users finish end-to-end coding tasks **2.1× faster** while offloading only **~2%** of requests — i.e., a small remote escape hatch absorbs spike risk almost entirely.

## Design Takeaways

1. The 2% offload / 98% local ratio is the sweet spot: buying a tiny amount of burst capacity from a remote provider eliminates almost all SLO violations, because violations concentrate in tail events.
2. Calibration of the timing model is the crux — an over-pessimistic model devolves into Eager (wasted spend), over-optimistic into Lazy (SLO breaks). Budget for continuous calibration against production traces.
3. The problem generalizes beyond LLMs to any self-hosted + API-federated serving tier (e.g., on-prem embedding services bursting to managed APIs).

## Relevance to Our Domain

Complements the llm-serving corpus (cache eviction policy studies, expert offloading, TPOT prediction) with the *cross-infrastructure* dimension: federation between owned GPUs and remote providers under SLO constraints. Directly actionable for agent-platform capacity planning and FinOps discussions.

## References

- Paper: https://arxiv.org/abs/2612.26123
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.26123
