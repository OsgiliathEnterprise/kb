---
title: 'IndexServe: Disaggregating the Indexer as a Service for Efficient Sparse-Attention
  LLM Serving'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: IndexServe: Disaggregating the Indexer as a Service for Efficient
  Sparse-Attention (arXiv:2611.41127)'
source_url: https://arxiv.org/abs/2611.41127
date: 2026-12-01
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# IndexServe: Disaggregating the Indexer as a Service for Efficient Sparse-Attention LLM Serving

## Overview
Sparse attention cuts attention cost by attending to only a small subset of historical tokens. But it introduces an **indexer** that must *score all* historical tokens to pick that subset — and the indexer's state still needs HBM storage that grows linearly with sequence length. In long-context serving, this index memory exhausts HBM at low request concurrency, capping batch sizes and throughput. **IndexServe** fixes this by disaggregating the indexer into a separate shared service, pooling its memory and computation across many inference instances so the serving engine's HBM no longer holds any context-growing state.

## Problem Statement
Sparse attention was adopted to reduce compute, but it shifts the bottleneck from FLOPs to **indexer memory**. Because each serving instance keeps its own growing index in HBM, long contexts fill HBM quickly even at modest concurrency — limiting batch size and thus throughput. The core question: can the indexer's storage and selection computation be moved out of the per-instance engine without adding unacceptable latency, given that remote selection sits on the critical path of *every* sparse-attention layer?

## Key Contribution
- **Indexer-as-a-service:** a dedicated index service that pools index memory and selection computation across multiple inference instances.
- The enabling insight: **index selection requires no model weights**, so it can be computed by a separate service rather than co-located with the model.
- A **graph-compatible runtime** plus **direct device-to-device communication** to keep remote-selection overhead low despite being on the per-layer critical path.
- **PagedIndex** and **length-aware dynamic scheduling** for efficient allocation/scheduling of dynamically growing, variable-length indexes in the shared service.

## Technical Approach
The design removes the *last context-growing state* from the serving engine's HBM. Each inference instance sends index-selection requests to the shared index service over direct device-to-device links; because no weights are involved, the service can be a lightweight, memory-pooling component. The graph-compatible runtime lets the remote selection integrate into the model's execution graph with minimal overhead, while PagedIndex pages the pooled index memory and the scheduler allocates work by index length so long indexes don't starve short ones.

## Results
Evaluated on **Ascend A3** with **DeepSeek-V3.2** and **GLM-5.1**:
- IndexServe's **peak output throughput is 2.46–10.35× that of vLLM, SGLang, and ECHO**.
- By removing the context-growing index state from engine HBM, it enables larger batches and higher sustained throughput in long-context serving.

## Relevance to Our Domain
This extends the KB's LLM-serving coverage to a specific and under-appreciated bottleneck: the *indexer* behind sparse attention. The disaggregation pattern (move a weightless, memory-heavy component into a shared service with device-to-device links) is a reusable systems idea analogous to KV-cache offloading and prefix-cache sharing already in the KB. It is especially relevant as long-context + sparse-attention serving becomes the default for frontier models.

## References
- Paper: https://arxiv.org/abs/2611.41127
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.41127
