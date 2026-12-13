---
title: 'Poppins: Why Move So Many Bytes? Accelerating Serverless LLM Cold Starts with
  Lossless Compressio'
diataxis: How-to Guide
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: Poppins: Why Move So Many Bytes? Accelerating Serverless LLM Cold
  Starts with (arXiv:2612.15109)'
source_url: https://arxiv.org/abs/2612.15109
date: 2026-12-10
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- how-to
---
# Poppins: Lossless-Compression Cold Starts for Serverless LLM Serving

> Title as returned by the arXiv API (truncated at "Compressio"); the paper's subject is lossless **compression** for serverless LLM cold starts.

## Overview
Poppins is, per its authors, the first serverless LLM serving system built entirely around **lossless compression of model weights**. Since cold-start time is dominated by weight loading capped by physical I/O bandwidth, and modern lossless coders shrink LLM weights substantially while GPUs decompress at very high throughput, transferring fewer bytes converts directly into faster instance startup.

## When to Use
Use this pattern when you operate serverless/multi-tenant LLM inference where cold starts (model weight loading) dominate cold-path latency, and you control the checkpoint format across storage, host memory, and RDMA paths.

## Procedure
1. **Compress weights losslessly at rest.** Store checkpoints in a *page-aligned split-plane* format so planes of the tensors can be streamed and decompressed independently at page granularity.
2. **Keep checkpoints compressed on every tier.** Carry the compressed form through storage, host memory, and RDMA transfer paths — never round-trip through uncompressed bytes off-GPU.
3. **Decompress into HBM on arrival.** Reconstruct native-precision weights directly in GPU memory with high-throughput GPU decompression kernels, so the I/O volume (not PCIe or GPU compute) is the bottleneck being cut.
4. **Pipeline the tiers.** Overlap storage read, host transit, RDMA, and GPU decompression in a multi-tier loading pipeline rather than sequential phases.
5. **Add cluster-level placement.** Use a fast model switcher for rapid on-GPU model swaps, plus a loading scheduler that picks the optimal target GPU and loading path per instance launch.

## Results (from the paper)
- Cold starts **1.59× faster on average** than serverless baselines; up to **42.7× vs vLLM**.
- Under production traces: **up to 5.05× better SLO attainment** and **3.79× cluster throughput** vs state-of-the-art serverless LLM systems.

## Verification
Confirm that end-to-end cold-start time scales with *compressed* bytes moved, not checkpoint size; check that decompression kernels keep GPU utilization headroom for actual inference (the win evaporates if decompression saturates SMs needed by the first batches).

## References
- Paper: https://arxiv.org/abs/2612.15109 (v1, 9 Dec 2026; cs.DC)
- Authors: Tiancheng Hu, Zijing Xu, Yilong Luo, Jin Qin, Shijiao Yu, Junhao Hu, Yuzheng Wang, Xiangyun Deng, Yang Liu, Zhongzhe Hu, Tao Xie
- Related: [[how-to-fast-serverless-llm-cold-starts-cairn]] (prewarm/share startup work — complementary: Cairn removes redundant work, Poppins shrinks bytes moved)
