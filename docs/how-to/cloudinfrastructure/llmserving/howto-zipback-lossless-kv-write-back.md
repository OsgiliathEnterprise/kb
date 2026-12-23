---
title: 'ZipBack: Lossless KV Compression with Write-Back'
diataxis: How-to Guide
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: ZipBack: Lossless KV Compression with Write-Back (arXiv:2612.34404)'
source_url: https://arxiv.org/abs/2612.34404
date: '2026-12-23'
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- how-to
---
# ZipBack: Agentic LLM Serving with Lossless KV Compression and Write-Back

**Authors:** Chanyoung Moon, Jinwoo Jeong, Jeongseob Ahn

## Overview

Agentic workloads repeatedly call a model with a growing conversation history. Serving engines reuse the history's KV cache and spill it into host memory when GPU memory is full, but host memory is scarce. ZipBack combines lossless KV compression with a write-back host tier to reduce memory demand without changing the cached values.

## Problem Statement

A replay of an agentic SWE-bench trace reveals two regimes. In the **recompute regime**, active sessions' working set exceeds the combined GPU and host capacity, and recomputation severely damages serving performance. In the **reuse regime**, the working set fits, so the main remaining cost is storing and loading cache data. The host-tier policy determines how much duplication and memory pressure occurs in the first regime.

## Procedure

1. Replay an agentic trace and determine whether the active working set fits in GPU plus host memory.
2. Compare the default write-through policy with write-back. Write-through makes the host tier inclusive of the GPU tier, causing the recompute regime to begin at a smaller working-set size.
3. For the write-back design, compress and decompress KV data on the GPU using a fixed-length code.
4. Use GPU idle time during each eviction for compression and bound the GPU resources needed for decompression.
5. Store compressed data in fixed-size host slots and validate that stores and loads remain efficient.
6. Measure host-memory use, cache-token capacity, throughput, and SLO compliance in both recompute and reuse regimes.

## Results

- Write-through needed up to twice the host memory of write-back to meet the same SLO.
- In the reuse regime, write-through and write-back had about the same cost.
- ZipBack's fixed-size slots allowed the host tier to hold 1.4× as many tokens.
- Even with compression, ZipBack stores and loads were faster than those of native SGLang.
- ZipBack met the SLO with 2–2.9× less host memory than write-through while matching or exceeding write-back throughput in the reuse regime.

## Relevance to Our Domain

This note complements the KB's KV-cache and serving notes. Its key distinction is between lossless compression, which preserves cache values, and memory-tier inclusion, which determines when recomputation begins. For agentic serving, both effects matter.

## References

- Paper: https://arxiv.org/abs/2612.34404
- HTML: https://arxiv.org/html/2612.34404v1
- PDF: https://arxiv.org/pdf/2612.34404
- DOI: https://doi.org/10.48550/arXiv.2612.34404
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.34404
