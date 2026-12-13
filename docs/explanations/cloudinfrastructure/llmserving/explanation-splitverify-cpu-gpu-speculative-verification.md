---
title: 'SplitVerify: CPU-GPU Speculative Verification for Exact Long-Context Decoding'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: SplitVerify: CPU-GPU Speculative Verification for Exact Long-Context
  Decoding (arXiv:2611.39543)'
source_url: https://arxiv.org/abs/2611.39543
date: 2026-12-01
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# SplitVerify: CPU-GPU Speculative Verification for Exact Long-Context Decoding

## Overview
When a long context's KV cache exceeds GPU memory, it must be offloaded to host memory and moved over PCIe — which often becomes the performance bottleneck. Speculative decoding amortizes that transfer cost across multiple drafted tokens. SplitVerify exploits a subtlety of the *verification* phase to recover exact (non-approximate) decoding while keeping part of the attention on the CPU, where it can read the offloaded KV cache 6–12× faster than PCIe.

## Problem Statement
Existing systems that combine KV offloading with speculative decoding face a false dichotomy:
- **Move the entire offloaded KV cache to the GPU for each verification step** — correct, but leaves the CPU underutilized even though it can read KV 6–12× faster than PCIe.
- **Run approximate attention on the CPU** — uses the CPU, but compromises model accuracy.

SplitVerify aims to get the CPU's bandwidth without sacrificing exactness.

## Key Contribution
- The observation that verification processes **γ+1 tokens at a time**, so the CPU can **reuse each fetched KV block across multiple query tokens** — this memory reuse is what makes CPU attention efficient enough to be worth it during verification.
- A per-layer **CPU-GPU partition of verification attention**: the CPU attends in place to a portion of the offloaded KV cache while the GPU handles the rest.
- A **simple cost model** that decides (a) when CPU-GPU partitioning is beneficial at all, and (b) how to optimally split the attention computation between the two processors.

## Technical Approach
Because only the verification phase is modified, SplitVerify stays compatible with any drafter and preserves exactness — it still computes full attention over the entire KV cache, just distributed across CPU and GPU. The cost model compares PCIe transfer cost against CPU compute cost for a given KV partition and picks the split that minimizes total verification time. This makes it a drop-in enhancement to offloaded speculative decoding rather than a new serving stack.

## Results
On A100 and H100 servers with **128K-token contexts**, SplitVerify achieves:
- Up to **2.5× higher decoding throughput** than a reimplementation of SpecStream.
- Up to **4.3× higher throughput** than TriForce, using TriForce's own evaluated model.

All while retaining exact full-attention semantics (no approximate CPU attention).

## Relevance to Our Domain
This extends our speculative-decoding and KV-offloading notes with a clean mechanism for the long-context regime where PCIe becomes the wall. The "reuse each KV block across γ+1 verification tokens" insight is the key transferable idea, and the cost-model-driven partition is a practical pattern for anyone building hybrid CPU-GPU serving. Pairs well with our notes on invalidated-KV speculative decoding (Callo) and disaggregated prefill-decode.

## References
- Paper: https://arxiv.org/abs/2611.39543 (15 pages, 7 figures, 9 tables)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.39543
- Compared systems: SpecStream — resource-efficient speculative decoding for long-context serving (https://arxiv.org/abs/2609.33184)
- Related KB notes: Callo (invalidated-KV speculative decoding); zero-copy KV offloading literature
