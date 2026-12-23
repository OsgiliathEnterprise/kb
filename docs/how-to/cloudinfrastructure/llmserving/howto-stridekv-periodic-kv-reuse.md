---
title: 'StrideKV: Periodic KV Cache Reuse for Efficient LLM Serving'
diataxis: How-to Guide
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: StrideKV: Periodic KV Cache Reuse for Efficient LLM Serving (arXiv:2612.35527)'
source_url: https://arxiv.org/abs/2612.35527
date: '2026-12-23'
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- how-to
---
# StrideKV — Periodic KV-Cache Reuse for Batched Long-Context Decoding

## Overview

StrideKV accelerates batched long-context decoding by replacing adaptive, per-request KV-cache corrections with a fixed retrieval schedule shared by the whole batch. With the default stride `s=2`, retrieval happens every second step; intervening steps reuse the GPU-resident working set across all requests.

## Problem Statement

Query-aware retrieval systems keep the full KV cache in CPU memory and a small working set on the GPU. Repeated selection and loading can dominate decoding: the paper reports up to 77.1% of the critical path at a 60K context. Adaptive reuse also creates batch-level bottlenecks when requests correct their working sets at different times.

## Key Contributions

- A batch-wide fixed schedule for KV retrieval and reuse instead of unaligned per-request corrections.
- Retrieval steps select entries using the current query; intervening steps reuse the GPU working set simultaneously for all requests.
- This removes repeated selection, CPU-to-GPU transfer, and synchronization stalls on reuse steps.
- Empirical evaluation on four models, 128K RULER, and LongBench v2.

## Technical Approach

1. Keep the full KV cache in CPU memory and maintain a small GPU-resident working set per query.
2. Choose a fixed stride shared across the batch; the paper uses `s=2` by default.
3. On retrieval steps, select KV entries using the current query.
4. On intervening steps, reuse the working set across the batch instead of triggering separate corrections.
5. Repeat the schedule during synchronous batched decoding.

The motivation is that adjacent queries often select largely overlapping tokens. The paper reports that retrieving every other step matches per-step top-1 predictions on 99.4% of decoding steps.

## Results

- Adaptive correction rates grew sharply with batch size in the baselines: 13.98% to 83.50% from B=1 to B=32 at 15K in a ShadowKV-based port, and 15.87% to 88.97% at 60K in FreeKV.
- In FreeKV, speculative recall overlap fell from 71.50% at B=1 to 3.60% at B=32, exposing 96.40% of recall on the critical path.
- StrideKV (`s=2`) stayed within 0.60 points on average on RULER and 0.34 points on LongBench v2 of ShadowKV accuracy.
- On A100, decoding throughput improved by 34.4–66.0% over ShadowKV across 60K–244K contexts.
- At 60K context and B=48, it outperformed same-backend adaptations of LServe, TokenSelect, RefreshKV, and FreeKV by 4.5–26.2×.

## Relevance to Our Domain

Relevant to LLM serving, batched inference, and long-context memory-bandwidth optimization. The fixed batch schedule is a practical design pattern for reducing retrieval overhead without requiring per-request adaptive correction.

## References

- Paper: https://arxiv.org/abs/2612.35527
- DOI: https://doi.org/10.48550/arXiv.2612.35527
- Code: https://github.com/iPPLab/StrideKV
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.35527
