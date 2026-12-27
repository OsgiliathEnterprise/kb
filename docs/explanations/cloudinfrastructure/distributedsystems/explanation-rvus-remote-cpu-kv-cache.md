---
title: 'Rivus: Out of HBM? Serving Infinite Remote CPU KV Cache at Local GPU Speed'
diataxis: Explanation
domain: cloud-infrastructure
topic: distributed-systems
source: arXiv (2612.40458)
source_url: https://arxiv.org/abs/2612.40458
date: '2026-12-24'
keywords:
- knowledge-base
- distributed-systems
- cloud-infrastructure
- explanations
---
# Rivus: Out of HBM? Serving Infinite Remote CPU KV Cache at Local GPU Speed

## Overview
Rivus is a distributed KV-cache framework designed to keep the entire cache in remote CPU memory while approaching local-GPU performance. It combines a data plane that reduces RDMA fragmentation and overlaps remote transfers with prefill computation, and a control plane that schedules cluster transfers around available compute time.

## Problem Statement
PagedAttention-style remote transfers can fragment RDMA traffic, and naïve layer-wise movement can interfere with GPU forward execution. A cluster also contains many concurrent KV load, offload, prefill, and decode transfers, so bandwidth alone does not determine whether a remote-cache design will meet latency targets.

## Key Contribution
- The data plane eliminates RDMA transfer fragmentation caused by PagedAttention.
- Layer-wise remote transfers overlap with prefill computation while minimizing interference with GPU forward execution.
- The control plane schedules transfers within the compute overlap window at the minimum bandwidth needed to finish on time.
- The framework is evaluated on GLM-5.3, DeepSeek-V4-Pro, and Llama 4 Maverick with representative workloads.

## Technical Approach
Rivus places the KV cache in remote CPU memory rather than local GPU HBM. Its data plane coordinates transfer fragmentation, layer-wise overlap, and GPU interference; its control plane adapts cluster scheduling to the remaining compute window. The design targets both cache-hit performance and prefill-heavy throughput, rather than optimizing only a single transfer.

## Results
- With the entire KV cache in remote CPU memory, Rivus achieves 95.4–99.7% of local-GPU performance across 16K–128K prefixes and 2K–8K extends, at 66.7–98.5% cache-hit rates.
- Against Mooncake, LMCache, and FlexKV, it achieves up to 19.9× lower time-to-first-token.
- At matched TTFT, it delivers up to 3.13× higher prefill-heavy throughput than the three baselines.

## Relevance to Our Domain
Rivus is relevant to distributed LLM serving where GPU memory is insufficient for long contexts and remote CPU memory must be used without surrendering latency. The results are workload- and model-specific; they do not imply that every remote-cache deployment will match local-GPU speed.

## References
- Paper: https://arxiv.org/abs/2612.40458
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.40458?fields=title,citationCount,year (citation check unavailable during this run)
