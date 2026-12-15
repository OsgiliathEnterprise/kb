---
title: What It Costs to Remember — The Hidden Energy Economics of Cached Context in
  LLM Agents
diataxis: Explanation
domain: ai-infrastructure
topic: agent-infrastructure
source: arXiv
source_url: https://arxiv.org/abs/2612.20495
date: 2026-12-15
keywords:
- knowledge-base
- agent-infrastructure
- ai-infrastructure
- explanations
---
# What It Costs to Remember — The Hidden Energy Economics of Cached Context in LLM Agents

## Overview
Prompt caching (reusing a previously computed prefix instead of recomputing it) is universally treated as a pure win: cheaper, faster, greener. This paper measures the **energy** dimension directly, across 127,764 real agent sessions and a three-gateway testbed, and finds that the "cache hit = always better" assumption fails in specific, predictable regimes. The headline result: under the right conditions, a cache *hit* can consume more energy than the cache *miss* it avoided.

## Problem Statement
Prior work optimizes cache hit *rate* and treats hit cost as a fixed improvement. Nobody had characterized the energy cost of a hit relative to the miss it displaces — which is the ratio that actually matters for the environmental and operational accounting of long-running agents.

## Key Contributions
- **Hit-rate inversion**: for long but low-information-density queries, cache hits can cost *more* energy than misses — up to **1.37×** on a 40k-token query with GPT-5 mini. Reusing a huge sparse prefix is not free.
- **Model-size inversion**: on a large deployed open-weight serving stack, the energy overhead of a cache hit is **~1.5× for GPT-OSS-120B but only ~0.3× for GPT-OSS-20B** — the economics of caching flip with model scale, so per-model cache policies are needed, not per-gateway defaults.
- **Real-world reality check**: across 127,764 production-style agent sessions, **87 % of sessions gain no prefix-reuse benefit at all**, and prefix-cache hit rates collapse from **92 % to 24 %** as session horizons grow — most agent traffic simply does not look like the workload caching was designed for.

## Technical Approach
Two complementary studies: a controlled testbed spanning three API gateways where energy is measured per request under matched hit/miss conditions (varying query length and information density, plus model scale on a deployed open-weight stack), and a large observational study of real agent sessions tracking prefix hit-rate decay over session length.

## Relevance to Our Domain
For agent-infrastructure planning this changes the default: caching is a *workload-matched* optimization, not a free good. Teams running long-horizon agents should measure hit-vs-miss energy ratios per model tier, budget for the fact that most sessions won't reuse prefixes, and consider skipping or truncating cache retention for long, sparse contexts. Cross-link: KV-Cheese (learned eviction) and the TierSim planning workflow address exactly this decision space.

## References
- Paper: https://arxiv.org/abs/2612.20495
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.20495
