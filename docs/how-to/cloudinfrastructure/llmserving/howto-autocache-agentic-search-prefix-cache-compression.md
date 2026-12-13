---
title: 'AutoCache: Agentic Search for LLM Prefix Cache Compression'
diataxis: How-to Guide
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: AutoCache: Agentic Search for LLM Prefix Cache Compression (arXiv:2612.03651)'
source_url: https://arxiv.org/abs/2612.03651
date: 2026-12-03
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- how-to
---
# AutoCache: Agentic Search for LLM Prefix Cache Compression

## Overview
**AutoCache** is an agent-driven framework that automatically discovers *compression and reconstruction programs* for LLM prefix caches. Given a model, a dataset, and an accuracy target, it searches a large combinatorial space of compression techniques to compose effective cache-compression recipes, refine existing methods, and find opportunities specific to the data or model architecture — including structure in recurrent states that prior work had not exploited.

## Problem Statement
Prefix caching (storing and reusing computed states for shared prefixes) avoids redundant prefill and cuts time-to-first-token, but cache capacity is limited: under pressure, entries must be evicted and later recomputed at full cost. The compression problem is harder than it looks because modern **hybrid architectures** keep recurrent state *and* sliding-window state in addition to KV caches — so a useful compressor must account for model architecture, workload characteristics, and reconstruction cost simultaneously. Hand-tuning such recipes per model/workload does not scale.

## Key Contribution
- **Agentic search over the compression program space**: instead of picking one technique, an agent explores compositions of factorization, quantization, entropy coding, and high-saliency cache-entry protection, refining candidates against the accuracy target.
- **Beyond KV caches**: extends the same machinery to recurrent state in hybrid models, discovering a **previously unexploited low-rank structure** in recurrent state that enables aggressive compression.
- **Recipe output**: the deliverable is a concrete, reproducible compression/reconstruction program for a given (model, dataset, accuracy target) triple — not just a benchmark number.

## Technical Approach
The agent treats cache compression as a program synthesis task: candidate programs combine primitives (factorization, quantization levels, entropy coders, saliency-based entry protection) and are evaluated on reconstruction quality against the accuracy target. The search is guided by measurements on the actual dataset, so the resulting recipe is workload-specific. For hybrid models, the agent separately targets KV, sliding-window, and recurrent states — and in the process finds that recurrent state carries exploitable low-rank structure, letting it compress the *entire* cache footprint rather than just the KV portion.

## Results
- On **RULER with 32K context**, AutoCache achieves **291.1× KV-cache compression on Qwen3.5-9B** versus **16.0×** for the strongest baseline — roughly an order of magnitude beyond prior art at the same accuracy target.
- By exploiting the low-rank structure in recurrent state, it reaches **222.6× compression of the total cache memory footprint** (all state types combined) in hybrid models.

## Relevance to Our Domain
A strong addition to the KB's **LLM serving / storage efficiency** coverage: prefix-cache hit rate and eviction policy are first-order levers for time-to-first-token and cost, and this paper shows that *automatically discovered* compression recipes can beat hand-picked baselines by ~18×. It also illustrates the broader pattern (cf. μSmith) of using agentic search to specialize systems — here, memory management — per model and workload.

## References
- Paper: https://arxiv.org/abs/2612.03651
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.03651
