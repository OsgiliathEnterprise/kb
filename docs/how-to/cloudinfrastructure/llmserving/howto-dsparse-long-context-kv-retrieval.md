---
title: 'DSparse: Long-Context KV Retrieval for Parallel Speculative Decoding'
diataxis: How-to Guide
domain: cloud-infrastructure
topic: llm-serving
source: arXiv (2612.45354)
source_url: https://arxiv.org/abs/2612.45354
date: '2026-12-29'
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- how-to
---
# DSparse: Long-Context KV Retrieval for Parallel Speculative Decoding

## Overview

DSparse improves parallel speculative drafting on long contexts by combining a local hidden-state window with sparse retrieval from the target model's existing key-value cache. The central observation is that a small set of target attention heads tends to attend to positions whose following tokens match the continuation being drafted. That signal is available before drafting starts, so it can be used to retrieve a bounded amount of earlier KV context without scanning the whole history.

## Problem Statement

Parallel drafters condition on target hidden states to propose several tokens in one forward pass. As sequences grow, caching and attending to the full hidden-state history becomes expensive. A local window bounds that cost but can discard earlier passages that later become relevant. The paper targets this gap between bounded local conditioning and useful long-range retrieval.

## Key Contribution

- Uses offline-selected target attention heads to identify contiguous KV spans associated with matching continuations.
- Aligns retrieved keys with the rotary positions of upcoming draft slots.
- Lets each draft layer attend to local context plus at most 32 retrieved entries per round.
- Evaluates the approach across three target models and six long-context and agentic benchmarks.

## Technical Approach and Procedure

1. Select four attention heads offline using the target model's behavior on matching continuations.
2. Use those heads to locate contiguous spans in the existing target KV cache.
3. Align the rotary positions of retrieved keys with the draft slots.
4. Combine local hidden-state conditioning with the sparse retrieved KV entries during drafting.
5. Measure greedy mean acceptance length and single-request decode speed against the evaluated baseline.

The retrieval budget is explicit: each draft layer sees local context and at most 32 retrieved entries per round. This is a design constraint to preserve when reproducing the method, not a claim that 32 entries are sufficient for every workload.

## Results

Across three target models, the abstract reports a 14.9%–21.2% improvement in greedy mean acceptance length over DFlash 2 and an 11.5%–19.2% improvement in single-request decode speedup, averaged over six long-context and agentic benchmarks. Analysis on Qwen3.5-9B indicates that the largest accuracy gains occur when matching continuations lie exclusively beyond the local window.

## Relevance to Our Domain

DSparse connects speculative decoding with KV-cache management for long-context serving. It is relevant to systems that need bounded drafting cost without losing useful long-range context, and it provides concrete acceptance-length and decode-speed metrics for comparison.

## References

- Paper: https://arxiv.org/abs/2612.45354
- DOI: https://doi.org/10.48550/arXiv.2612.45354
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.45354

## Grounding

Checked on 2026-12-29 against the arXiv abstract page and API record. This is an original synthesis based on the abstract; no full-text reproduction or independent result verification was attempted. Semantic Scholar returned HTTP 429, and targeted web_search and SearXNG queries returned no usable related-work results.
