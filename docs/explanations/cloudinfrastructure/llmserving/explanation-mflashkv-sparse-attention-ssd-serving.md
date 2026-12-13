---
title: 'MFlashKV: LLM Model and Storage Infrastructure Co-Design for High-Performance
  Sparse Attention Serving'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: MFlashKV: LLM Model and Storage Infrastructure Co-Design for High-Performance
  (arXiv:2612.09588)'
source_url: https://arxiv.org/abs/2612.09588
date: 2026-12-06
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# MFlashKV: Model–Storage Co-Design for Sparse Attention Serving

*Weiqi Xu, Weiwei Chen, Xunhao Lai, et al. arXiv:2612.09588 (cs.DC; cs.AI), submitted 2026-12-06.*

## Overview
MFlashKV serves the KV cache of sparse-attention LLMs from an HBM–SSD hierarchy — skipping expensive host DRAM entirely — by making *when* KV blocks are selected a model design decision, so cross-node SSD read latency hides behind inference computation.

## Problem Statement
Multi-turn agent workflows accumulate enormous KV histories across tool calls and reasoning turns. Even with sparse attention, relevant blocks shift dynamically across steps, so the full KV state must be retained — quickly exhausting GPU HBM and host DRAM. Offloading cold KV to a disaggregated SSD pool is cheap and scalable but suffers long cross-node read latency. Existing sparse-attention offloading systems treat the model as a black box and therefore cannot overlap fetches with computation.

## Key Contribution
- **Timing as a model choice**: a trained 2-layer lookahead produces the *actual* KV selections that attention will consume — no speculative prediction and no correction pass — which creates separated windows for selection vs. fetching.
- **Lean windows**: learned index compression plus a shared, page-aligned KV representation; the index lives in HBM and every missing KV block costs exactly one 4 KiB SSD read.
- **Cache planning**: one exact-LRU HBM pool per GPU shared across layers and requests, warmed from prefill selections, bounds misses per window.
- **GPU-driven transport**: batches asynchronous local/remote SSD accesses with zero per-I/O CPU work at either endpoint.
- **Production validation**: applied to MiniMax-M4, a 3T-parameter-class production model; accuracy preserved, HBM-level throughput achieved with KV on SSD.

## Technical Approach
The co-design contract: the model guarantees lookahead visibility of future KV needs; the storage layer exploits the resulting selection/fetch windows to prefetch deterministically. Because selections are exact (trained, not predicted), the system avoids speculative-prefetch correction overheads that plague black-box offloaders.

## Results
Against Janus (state-of-the-art speculative prefetching): **1.5–1.8× output throughput** and **48–52% lower per-output-token latency**, while eliminating host DRAM from the KV hierarchy.

## Relevance to Our Domain
Agent-heavy serving is the workload that breaks naive KV offloading: long histories, dynamic block reuse, cross-node storage. MFlashKV is a concrete blueprint for HBM-SSD KV tiers in distributed serving — relevant to our serving-infrastructure notes (KV cache management, disaggregated architectures) and to capacity planning, since it removes host DRAM from the cost curve.

## References
- Paper: https://arxiv.org/abs/2612.09588
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.09588
