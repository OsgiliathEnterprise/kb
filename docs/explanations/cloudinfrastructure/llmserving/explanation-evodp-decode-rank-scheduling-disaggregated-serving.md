---
title: EvoDP — Capacity- and Prefix-Aware Decode Rank Scheduling in Disaggregated
  LLM Serving
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: arXiv
source_url: https://arxiv.org/abs/2612.26085
date: 2026-12-17
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# EvoDP — Capacity- and Prefix-Aware Decode Rank Scheduling in Disaggregated LLM Serving

## Overview
In prefill/decode (P/D) disaggregated serving with **data-parallel attention (DPA)**, one decode instance is split into multiple ranks, each owning an independent, finite KV cache. Scheduling requests onto ranks then faces a two-sided dilemma: greedy **prefix affinity** (keep a request on the rank that already cached its prefix) can exhaust memory on ranks holding popular prefixes and trap requests in local allocation queues; pure **load-only balancing** spreads work but throws away cached prefixes and forces KV state re-transfers. EvoDP is an intra-instance decode-rank scheduler that satisfies all three goals at once: capacity-safe admission, high prefix reuse, and balanced multi-rank execution.

## Problem Statement
- DPA decode ranks have independent KV caches — hot shared prefixes (system prompts, common few-shot sets) concentrate on single ranks.
- Prefix-affinity routing → head-of-line blocking in per-rank allocation queues once a hot rank runs out of KV memory.
- Load-balancing routing → cache misses, extra KV traffic between prefill and decode nodes, degraded TTFT.
- Existing schedulers optimize one axis and regress the others.

## Key Contribution
EvoDP composes three cooperating mechanisms in the controller:
1. **Capacity-gated admission** — requests are admitted against *asynchronous worker capacity reports*, so a rank never receives more work than its current free KV budget can absorb (prevents queue traps).
2. **Bounded preferred-rank scoring** — each request gets a small set of candidate ranks scored by *prefix locality* and *multi-resource workload* (not just token counts), balancing cache reuse against live load.
3. **Cross-rank spill with queue-head protection** — when a rank saturates, selected requests spill to other ranks, while the requests already at queue heads are protected so spill doesn't starve the head-of-line.

## Results (GLM-5.3, 3 prefill nodes + 2 decode nodes, 40 H200 GPUs, production trace replay)
- **-45.6% logical KV traffic** and **+3.9% 4-second TTFT goodput** vs. token-count balancing.
- **-44.6% TTFT p99** vs. cache-aware routing under normal load.
- Under decode memory pressure: **92.0% attainment** of a 4 s TTFT SLO, vs. 84.3% (token-count) and 61.5% (cache-aware); TTFT p99 reduced 44.9% and 89.8% respectively.

## Relevance to Our Domain
Decode-rank scheduling is the next optimization layer after P/D disaggregation itself becomes standard: with prefix caching and DPA now common in serving stacks, hot-prefix KV exhaustion is a realistic SLO killer for chat/agent workloads with shared system prompts. EvoDP's numbers quantify the cost of the naive policies (affinity-only vs. load-only) that off-the-shelf routers implement, and its controller-side admission gating is a reusable pattern for any finite-resource worker pool. Complements the KB's notes on KV reuse, PD disaggregation, and SLO-aware routing.

## References
- Paper: https://arxiv.org/abs/2612.26085 (cs.DC, cs.LG; submitted 2026-12-16)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.26085?fields=title,citationCount,year
