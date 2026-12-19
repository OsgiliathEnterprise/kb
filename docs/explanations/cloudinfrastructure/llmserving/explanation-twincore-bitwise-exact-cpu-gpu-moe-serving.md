---
title: TwinCore — Bitwise-Exact CPU/GPU Hybrid MoE Serving Under Memory Pressure
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: TwinCore — Bitwise-Exact CPU/GPU Hybrid MoE Serving Under Memory Pressure
  (arXiv:2612.28716)'
source_url: https://arxiv.org/abs/2612.28716
date: 2026-12-19
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# TwinCore: Native-Exact Heterogeneous CPU/GPU Serving for Memory-Constrained MoE Inference

## Overview
Xiao et al. (Dec 2026) attack the classic "CPU offload breaks reproducibility" problem for Mixture-of-Experts serving. Prior hybrid systems run the same model in two numerical worlds — AVX2 CPU kernels vs Tensor Core / flash kernels on GPU — so offloaded steps drift from the GPU reference and vLLM-style prefix caches go stale. TwinCore computes selected MoE FFN steps on the CPU **bit-for-bit identically** to the GPU, so offloading stops changing output.

## Problem Statement
Memory-constrained MoE deployment offloads expert computation to CPU, but numerically divergent backends destroy output determinism, evaluation reproducibility, and KV/prefix-cache reuse. The gap is worst for fused experts, where matmul, SiLU and elementwise multiply happen as one fused GPU kernel.

## Key Contribution
- **Bitwise CPU equivalence for unfused and fused experts**: output channels are mapped to AVX2 lanes to reproduce Tensor Core accumulation order *and* fused-activation arithmetic.
- **Shared weight layout**: one host-resident layout serves both CPU compute and GPU upload — no staging conversion, no duplicate copies.
- **Stepwise eligibility + in-place recovery**: an eligibility gate decides per step whether CPU execution is safe; ineligible steps recover directly on the GPU, preserving exactness.

## Results
On Qwen4-35B-A3B-FP8 and BF16 Qwen3-Omni-30B-A3B (text thinker):
- Eligible CPU steps match the reference GPU logits **bitwise**; stepwise output always matches the original GPU result.
- Batch-16 FP8 resident expert weights: **15 GiB** GPU → **156.1 tok/s** = 2.10× vs GPU staging, at 97.8% of the best non-exact hybrid system's throughput; median +45.78% over online serving.
- BF16: 23 GiB GPU → 2.34× vs staging at 88.9% of hybrid throughput.
- vLLM integration: multi-turn prefix reuse 114 → **272 tokens/request**, mean TTFT −41.81% — the first hybrid MoE stack where prefix caching stays trustworthy under offload.

## Relevance to Our Domain
Practical recipe for single-GPU / edge MoE serving where both memory headroom *and* deterministic outputs (evals, caching, regression tests) matter. Demonstrates that numerical exactness across heterogeneous backends is an achievable systems property, not a fundamental limit — relevant to any heterogeneous inference stack design.

## References
- Paper: https://arxiv.org/abs/2612.28716
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.28716?fields=title,citationCount,year
- Related: [[explanation-moe-offloading-single-gpu]], [[explanation-route-sizer-ep-sizing]]
