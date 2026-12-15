---
title: BOLT-KV — Rethinking KV Movement in Confidential LLM Serving
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: BOLT-KV: Rethinking KV Movement in Confidential LLM Serving (arXiv:2612.22447)'
source_url: https://arxiv.org/abs/2612.22447
date: 2026-12-15
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# BOLT-KV: Rethinking KV Movement in Confidential LLM Serving

## Overview

Confidential computing (CC) on GPUs — e.g. NVIDIA H100 in confidential mode — encrypts CPU↔GPU traffic and protects data in use, making it attractive for regulated LLM hosting. But the encryption path throttles transfer concurrency, and LLM serving leans heavily on transfers: KV caches constantly move between GPU and CPU memory to support long contexts and many concurrent requests. BOLT-KV (Takahashi et al., Dec 2026) shows precisely how CC turns background KV movement into a latency disaster for *other* requests, and fixes it with transfer scheduling rather than new hardware.

## Problem Statement

On an H100 with CC enabled, running background KV offload for some requests cuts vLLM decoding throughput for everyone else by ~30%, while the identical transfer workload on a non-CC system is nearly free. Two CC-specific interference modes are identified:

1. **Legacy default stream coupling** — CUDA's legacy default stream serializes work, so an "unrelated" foreground operation gets delayed behind a background transfer.
2. **Bulk-vs-small transfer interference** — a large transfer in one direction delays the small per-token transfers other requests depend on, even when they use separate streams.

Foreground delay closely tracks the remaining time of the active bulk transfer, and naive stream isolation just relocates the bottleneck to output readback.

## Key Contribution

- A systematic characterization of CC-induced transfer interference in vLLM/SGLang serving.
- **BOLT-KV**: eliminate avoidable legacy-stream coupling, and slice selected KV movements into separately submitted, byte-bounded chunks. Each chunk boundary is a scheduling gap where foreground work can slip in, while ordering and completion dependencies are preserved.

## Results

| System | Workload | Metric | Before → After |
|---|---|---|---|
| SGLang | GPU→CPU KV offload | throughput (% of no-movement baseline) | 78.5% → **99.7%** |
| SGLang | GPU→CPU KV offload | p99 inter-token latency | 101 ms → **8 ms** |
| vLLM KV-store backend | GPU→CPU | throughput (% baseline) | 80.1% → **88.5%** |
| vLLM KV-store backend | GPU→CPU | p99 latency | 74 ms → **41 ms** |

CPU→GPU KV restoration transfers see reduced foreground disruption as well.

## Relevance to Our Domain

As confidential / TEE-based AI hosting becomes a compliance requirement for enterprise LLM platforms, the assumption that "offloading is a background cost" breaks. BOLT-KV's chunked-transfer pattern (byte-bounded submissions to create scheduling opportunities) is a reusable technique for any encrypted high-bandwidth path, not just KV caches.

## References

- Paper: https://arxiv.org/abs/2612.22447
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.22447?fields=citationCount,year
