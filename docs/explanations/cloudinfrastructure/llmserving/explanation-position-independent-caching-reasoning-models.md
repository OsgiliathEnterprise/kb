---
title: 'Fast to Start, Slow to Finish: Revisiting Position-Independent Caching for
  Reasoning Models'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: Fast to Start, Slow to Finish: Revisiting Position-Independent Caching
  for (arXiv:2611.41720)'
source_url: https://arxiv.org/abs/2611.41720
date: 2026-12-01
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# Fast to Start, Slow to Finish: Revisiting Position-Independent Caching for Reasoning Models

## Overview
Prefix caching rarely helps when prompts share text chunks in *varying orders* — the shared prefix is not actually shared. **Position-independent caching (PIC)** addresses this by prefilling each chunk separately offline, reusing those compiled KV caches at any position, and recomputing a small share of tokens online to restore cross-chunk attention. PIC cuts first-token latency on short answers — but for long reasoning chains, first-token latency no longer reflects the time actually saved. This paper revisits eight PIC methods in a unified reimplementation and proposes a training-free recipe that fixes most of the accuracy damage.

## Problem Statement
Reasoning models produce long chains-of-thought, so the metric that matters shifts from time-to-first-token to **total completion throughput and accuracy**. Published PIC methods were evaluated on short-answer workloads where TTFT dominates; under long reasoning they can lose accuracy *and* even finish requests later than a plain full prefill. The paper asks: why does a PIC cache damage reasoning, and can the damage be repaired without training?

## Key Contribution
- A **unified reimplementation** of eight published PIC methods, evaluated on four reasoning models across three QA benchmarks (12 model-benchmark cells).
- A **mechanistic diagnosis** of how PIC caches damage reasoning, obtained by replaying full-prefill's output over the cache.
- A **training-free recipe** that combines three repair steps and outperforms every published method at the same recompute budget.

## Technical Approach (the three-step recipe)
The damage is traced to a specific mechanism, and each step targets part of it:
1. **Standalone compilation is the root cause.** Compiling chunks in isolation introduces a *displacement* that is largely shared across prompts.
2. **Compile behind one fixed text.** Because the displacement is shared, compiling all chunks relative to a single fixed anchor text offsets much of it *offline*, leaving only the remainder to be handled online.
3. **Propagate the mean change of recomputed tokens.** The tokens that are recomputed online reveal their chunk's positional shift; propagating their mean change reduces the residual damage further.

Assembling these three steps yields a training-free recipe that needs no model changes.

## Results
- At **≤20% recompute**, the published PIC methods **lose accuracy against full prefill** and generate *more* tokens in most of the 12 model-benchmark cells; **two of them can even finish requests later than full prefill** in serving.
- The authors' recipe **outscores each published method at the same 20% recompute in 10–12 of the 12 cells** and generates fewer tokens in 9–11.
- In serving on an **H20 GPU**, the recipe reaches **1.6–2.5× full prefill's peak completion rate** over the loads tested.

## Relevance to Our Domain
This is a direct correction to a common LLM-serving assumption: that position-independent/prefix caching is a free win for latency. For reasoning workloads — now a large share of production inference — the honest metric is end-to-end completion, and naive PIC can be a net loss. The diagnostic (replay full prefill over the cache to localize damage) and the three-step repair are concrete, reusable techniques for anyone tuning KV-cache strategies for long-chain models. It slots naturally beside the KB's other prefix-caching and sparse-attention serving notes.

## References
- Paper: https://arxiv.org/abs/2611.41720
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.41720
