---
title: 'Ferry: Coordinated Expert Movement in Lossless Batched MoE Offloading'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: Ferry: Coordinated Expert Movement in Lossless Batched MoE Offloading
  (arXiv:2612.14885)'
source_url: https://arxiv.org/abs/2612.14885
date: 2026-12-10
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# Ferry: Coordinated Expert Movement in Lossless Batched MoE Offloading — System Reference

## Overview
Tang, Fei, Ji, Wang, Zhao, Zhang, Liu & Chen (arXiv:2612.14885, submitted 2026-12-09, 19 pp.) present **Ferry**, a **lossless** MoE offloading system that coordinates expert movement (caching, prefetching, transport) to minimise exposed PCIe transfer time at batch sizes 1–32.

## The Batching Backfire for MoE
Batching amortises weight transfers when offloading dense LLMs, but for mixture-of-experts models it can *backfire*: requests in a batch activate **different experts**, so a larger batch may require more experts than the GPU cache can hold and more PCIe transfers than computation can hide. Fixing these bottlenecks in isolation fails — better caching leaves fewer reliable prefetch candidates, while shorter transfers let more prefetches fit in the compute–transfer overlap window. Hence the need for *coordination*.

## Architecture: three integrated components
| Component | Mechanism |
|---|---|
| **Lookahead cache** | Combines decayed access history with next-step forecasts from an expert activation predictor to retain experts with high near-term demand |
| **Window-aware prefetcher** | Measures the compute–transfer overlap window online and adjusts prefetch depth to maximise expected latency savings |
| **Expert transport pipeline** | Overlaps transfers of **losslessly compressed** weights with GPU-side decompression |

Supporting infrastructure: expert activation predictor + shared GPU frame pool. "Lossless" means no quantisation/approximation of expert weights — compression is on the transport path only.

## Benchmarks & Results
- **Models**: SwitchTransformer-large-128, Qwen3-30B-A3B, Mixtral-8x7B
- **Hardware**: RTX 4090D and A40; batch sizes 1–32
- **Baselines**: vLLM, llama.cpp, DeepSpeed, MoE-Infinity, Diff-MoE (fastest baseline taken)
- **Decode throughput**: **1.18–2.95×** the fastest baseline
- **Time-to-first-token**: **−34.0% average** vs the lowest-latency baseline

## When to Use
Single-node MoE serving where model weights exceed GPU memory and offloading is unavoidable, especially mid-batch (8–32) where expert-diversity pressure peaks. If lossy compression is acceptable, quantised offloading baselines may still win on raw bandwidth; Ferry is the reference point for the *lossless* regime.

## References
- Paper: https://arxiv.org/abs/2612.14885
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.14885
