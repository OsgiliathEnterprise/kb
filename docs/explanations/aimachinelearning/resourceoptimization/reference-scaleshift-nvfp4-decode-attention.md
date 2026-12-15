---
title: ScaleShift — NVFP4 Decode-Attention Kernel Reference (Block-Scale Shifting
  on Blackwell)
diataxis: Explanation
domain: ai-machine-learning
topic: resource-optimization
source: arXiv
source_url: https://arxiv.org/abs/2612.20134
date: '2026-12-15'
keywords:
- knowledge-base
- resource-optimization
- ai-machine-learning
- explanations
---
# ScaleShift — NVFP4 Decode-Attention Kernel Reference (Block-Scale Shifting on Blackwell)

## Overview
Decode attention reads the entire KV cache every token, so it gates long-context serving throughput. Serving engines on datacenter Blackwell have moved to 4-bit NVFP4 KV caches to cut HBM footprint and traffic — but the authors find decode attention then **stops being memory-bound**: once KV reads get fast, two SM-side bottlenecks dominate in the trtllm-gen kernel that engines like vLLM use. ScaleShift restructures the computation to remove both, recovering up to 93% of peak memory bandwidth.

## Bottleneck Analysis (the reusable insight)
1. **Register-mediated dequantization**: every FP4 key/value must pass through registers to be dequantized before reaching Tensor Cores.
2. **Running-maximum softmax**: maintaining the online max forces cross-warp reductions and repeated rescaling of intermediate outputs and running sums.

## Design (what ScaleShift changes)
| Bottleneck | Technique |
|---|---|
| Dequantization path | Feed raw FP4 K/V straight into mixed-precision MMAs; apply NVFP4 **block scales to per-block partial results and attention probabilities** instead of per-element dequant |
| Running max | Use a **fixed maximum**; prevent exp overflow with a power-of-two scale that shifts the representable range |

## Measured Numbers (B200, as reported)
- Decode attention: up to **1.50×** over trtllm-gen with the same NVFP4 format; up to **93% of peak memory bandwidth**.
- Integrated in vLLM, three models: decode steps up to **1.23×**, end-to-end throughput **+1.15×** on a decode-heavy workload.
- Accuracy comparable to trtllm-gen on reasoning and long-context benchmarks.
- Code: https://github.com/bosungan/ScaleShift

## When This Matters / Caveats
- Relevant when serving long contexts on Blackwell (B200-class) with NVFP4 KV caches; the win shrinks if your decode is still genuinely bandwidth-bound (smaller caches, shorter contexts).
- Fixed-max softmax is safe here because of the power-of-two range shift; do not port the trick without the overflow analysis.
- Baseline is the trtllm-gen kernel specifically — kernel-level comparisons against other FP4 attention implementations may differ.

## Relevance to Our Domain
Concrete data point for LLM serving optimization on next-gen GPUs: quantization moves bottlenecks, it does not remove them — profile which stage (dequant, softmax reductions) saturates the SM before assuming "smaller KV = proportional speedup." Pairs with our KV-cache compression survey, NARIQ 1-bit KV note, and the Blackwell serving reference.

## References
- Paper: https://arxiv.org/abs/2612.20134 (arXiv:2612.20134, cs.LG/cs.DC, submitted 2026-12-12)
- Code: https://github.com/bosungan/ScaleShift
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.20134
