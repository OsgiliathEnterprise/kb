---
title: 'SluiceKV: Coordinating KV Cache I/O and GPU Admission in LLM Serving'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: SluiceKV: Coordinating KV Cache I/O and GPU Admission in LLM Serving
  (arXiv:2612.39579)'
source_url: https://arxiv.org/abs/2612.39579
date: 2026-12-23
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# SluiceKV — When a KV-Cache Fetch Is Not Useful

## Overview
SluiceKV addresses a hidden cost in tiered KV-cache systems: data can be fetched from SSD and still be useless. A native prefetch request may finish after the server has discarded the pages, and a page may arrive in time yet be evicted before it is consumed. The system coordinates storage I/O, page lifecycle, and GPU admission instead of optimizing cache hit rate alone.

## Problem Statement
Aggregate cache statistics can conceal two failure modes. First, fetches can be issued for pages whose lifetime has already ended. Second, fetched pages can be displaced before use, especially when admission promotes too much work at once. The cost of recomputing a prefix can also become lower than the cost of transferring it from a slow tier.

## Key Contribution
- A page-lifecycle ledger that distinguishes discarded transfers from evictions before use.
- Admission decisions based on observed evictions and urgent waits, rather than raw hit rates.
- Early termination of reads when recomputation becomes preferable or a deadline is at risk.
- Split background writes so reads can proceed between chunks.

## Technical Approach
The system tracks each page from prefetch through transfer, admission, eviction, and consumption. Tensor-parallel ranks retain the longest contiguous prefix shared by every rank's confirmation. StreamRelease coordinates transfers with serving work, while split writes expose earlier chunks to readers without waiting for the full write.

## Results
For Llama 3.1 8B on a SATA SSD, SluiceKV reports:
- Mean time-to-first-token target attainment rising from **91.46% to 94.38%**.
- **37.4% less** disk read volume.
- Higher write volume and a larger p95 inter-token gap, showing that reduced read traffic can come with a tail-latency trade-off.

## Relevance to Our Domain
Cache efficiency should be measured by useful hits and completed requests, not by bytes transferred or nominal hit rate. Observability should include page lifetime, eviction-before-use, recomputation choices, and tail latency.

## References
- Paper: https://arxiv.org/abs/2612.39579
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.39579
