---
title: 'XPool: A Zero-Redundancy, Near-Zero-Overhead Multi-Tier KV Pool for Sparse-Attention
  LLM Serving'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: XPool: A Zero-Redundancy, Near-Zero-Overhead Multi-Tier KV Pool for
  Sparse-Attention (arXiv:2612.05921)'
source_url: https://arxiv.org/abs/2612.05921
date: 2026-12-04
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# XPool: A Zero-Redundancy, Near-Zero-Overhead Multi-Tier KV Pool for Sparse-Attention LLM Serving

## Overview

XPool (cs.DC) rethinks multi-tier KV cache management for sparse-attention LLM serving under prefill-decode (PD) disaggregation. Native sparse attention cuts per-step compute and KV reads, but models still retain the *full* KV history — so GPU HBM is exhausted before long-context decoding ever saturates compute. The existing answer, host-backed "GPU-as-Cache" offloading, duplicates every GPU-cached entry in host DRAM; as HBM capacity approaches DRAM capacity on modern GPUs, that duplication caps how much of the growing HBM can become usable KV capacity and lets offload overhead erode throughput. XPool flips the paradigm to **GPU-as-Capacity**: each main KV entry lives in exactly one tier at steady state, so adding GPU memory *linearly* expands distinct KV capacity (C → C + G) with no redundant copies.

## Problem Statement

1. Sparse attention reduces per-step work but not KV storage; long-context decode is HBM-bound before it is compute-bound.
2. Multi-tier "GPU-as-Cache" offloaders store duplicate copies across GPU and host, so the extra HBM does not translate into extra distinct KV capacity, the design lacks HBM hardware scalability, and the writeback/recall traffic can degrade throughput instead of improving it.

## Key Contribution

- A zero-redundancy multi-tier KV pool where each main KV entry resides in a single tier at steady state — GPU memory becomes additional KV *capacity*, not a cache duplicate.
- An **in-graph Token-Level KV Manager** that keeps the bidirectional writeback-recall chain off the critical path: prefill-heat-based placement, bucket-based eviction, MoE-window exchange on index-sharing layers, and local resolution-attention fusion on index-computing layers.
- A **PCIe Manager** using pause-gated, chunked, dual-stream ingestion that isolates urgent writebacks while RDMA continues in the background.
- Measured on an eight-GPU server node with HY4 and DeepSeek-V3.2: up to **3.44× active decode batch size** and **62.6% higher throughput** over same-engine GPU-only serving; up to **1.46× concurrency** and **2.51× throughput** over SGLang + HiSparse; the PCIe Manager alone contributes 14% more throughput.

## Technical Approach

The design splits responsibility between two managers. The Token-Level KV Manager runs inside the compute graph and makes placement/eviction decisions at token granularity (prefill heat decides initial tier, buckets bound eviction cost, and index-sharing vs. index-computing layers get different exchange/fusion treatment). The PCIe Manager owns the host↔GPU movement: ingestion is chunked and dual-streamed with pause gating so that urgent writebacks are isolated from bulk RDMA transfers, keeping recall latency out of the decode critical path. Because entries are not duplicated, capacity scales linearly with HBM — a property the GPU-as-Cache family structurally cannot match as HBM/DRAM capacities converge.

## Results

- vs same-engine GPU-only: up to 3.44× active decode batch size, +62.6% throughput.
- vs SGLang + HiSparse: up to 1.46× concurrency, 2.51× throughput.
- PCIe Manager contribution: +14% throughput.

## Relevance to Our Domain

LLM serving and KV-cache management are recurring topics in this KB (KVCompass, MosaicKV, prefix-cache studies, eviction-policy benchmarks). XPool contributes a distinct architectural point of view: when HBM is nearly as large as host DRAM, *deduplication* — not caching — is what makes offloading pay off. It is a useful counterpoint to the GPU-as-Cache designs (e.g., SGLang+HiSparse-style) already covered, and its PD-disaggregated setting connects directly to our notes on prefill/decode disaggregation and cross-tenant cache behavior.

## References

- Paper: https://arxiv.org/abs/2612.05921
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.05921
- Authors: DongHua Jiang, YuQing Yang, YangJia Hu, Wei Liu, Kai Liu, JianChen Zhu
