---
title: How Predictable Is Expert Routing in MoE Models? — A Measurement Study for
  LLM Serving
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: How Predictable Is Expert Routing in MoE Models? — A Measurement Study
  for (arXiv:2612.13265)'
source_url: https://arxiv.org/abs/2612.13265
date: 2026-12-09
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# How Predictable Is Expert Routing in MoE Models?

## Overview

This measurement study quantifies a question that every MoE serving optimization quietly assumes: **can we know which experts a token will activate before the router actually runs?** Across 16 open-weight MoE models, the authors build a unified framework for predicting token-level expert activations — including for *future* decoding steps — and measure how much of the routing decision is genuinely predictable.

## Problem Statement

Many serving techniques for Mixture-of-Experts (expert prefetching, load balancing, speculation, expert caching on slow tiers) only pay off if expert demands can be anticipated ahead of the forward pass. Yet there was no systematic characterization of *how much* routing structure exists, *which signals* carry it, and *when* it is usable in practice.

## Findings

1. **Next-token routing is highly predictable**: roughly **90% of a token's expert activations** can be predicted — but predictability decays steeply with horizon, falling to about **18% at 64 decoding steps ahead**.
2. **Where the signal lives**: the framework decomposes contributions of routing signals across layers and steps, showing which layers/steps carry exploitable structure (measured across 16 MoE models).
3. **Trained predictors capture about half of next-step predictability**; the remainder fundamentally depends on **tokens not yet sampled** — an information-theoretic ceiling for purely input-side predictors.
4. **Systems payoff**: the paper translates measured predictability into a **windowed-planning policy** and shows it can cut modeled end-to-end decode time by **12–14% in a single-user setting where experts are cached over a slow link** (the regime where prefetching matters most).

## Operational Takeaways for LLM Serving

- **Short horizons are exploitable, long horizons are not**: design prefetch/overlap windows around the ~few-step horizon where predictability is high; 64-step speculative expert loading is mostly wasted work.
- **Expect a predictor ceiling**: ~half of next-step routing structure is learnable from history; plan cache/transfer policies that degrade gracefully to the measured predictability floor.
- **The payoff is regime-dependent**: the 12–14% decode-time win appears when experts don't fit in fast memory (slow-link expert caching). If all experts fit on-GPU, routing prediction buys little for single-user decode.
- Code is public, so these numbers can be re-derived for your own candidate models before investing in prefetch machinery.

## References

- Paper: https://arxiv.org/abs/2612.13265 (cs.LG; AMD Research / Rutgers / UMBC)
- Related: [[reference-moe-core-expert-offloading-residency]], [[explanation-expert-scaler-moe-hot-expert-replication]], [[how-to-isomoe-placement-invariant-moe-inference]]
