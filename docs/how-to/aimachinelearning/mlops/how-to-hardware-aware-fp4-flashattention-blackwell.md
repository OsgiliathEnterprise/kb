---
title: 'Hardware-Aware FP4 FlashAttention-4: Exploiting Blackwell FP4 Tensor Cores'
diataxis: How-to Guide
domain: ai-machine-learning
topic: ml-ops
source: arXiv
source_url: https://arxiv.org/abs/2609.04105
date: 2026-09-03
keywords:
- knowledge-base
- ml-ops
- ai-machine-learning
- how-to
---
# Hardware-Aware FP4 FlashAttention-4: Exploiting Blackwell FP4 Tensor Cores

## Overview

Blackwell's 4-bit floating-point (FP4) tensor cores do not automatically make attention faster — once the matrix products shrink, softmax conversion and on-chip data dependencies dominate. This paper closes that gap with two hardware-aware paths for FlashAttention-4: **Direct-P** for noncausal inference, which maps attention scores directly to FP4 probabilities (up to 2.13× BF16 forward throughput on an NVIDIA GB200), and a causal path that feeds the forward quantization straight into backward, reconstructing probabilities from saved quantized queries/keys with FP8 gradient operands — accelerating a complete single-GPU 8B-parameter update by up to 1.14×.

## Problem Statement

- Naive FP4 attention on Blackwell underperforms: the GEMMs become cheap enough that softmax conversion and on-chip dependencies become the bottleneck
- Causal (autoregressive) training needs gradients, but quantizing probabilities for backward is lossy — naive MXFP4 probability/value training trajectories **diverge** in every configuration tested

## Key Contribution

- **Direct-P (noncausal inference)**: skip the FP32/BF16 probability materialization entirely — map scores directly to FP4 probabilities; up to 2.13× BF16 forward throughput on GB200
- **Causal training path**: pass the forward quantization directly into backward; reconstruct probabilities from saved *quantized* queries and keys, use FP8 gradient operands → up to 1.14× speedup for a full single-GPU 8B update
- **Distributed-training recipe**: keep FP8 (not FP4) for probabilities and values in matched distributed training — every tested MXFP4 probability/value trajectory diverges

## Technical Approach

1. **Profile the real bottleneck**: on Blackwell, measure where time goes once GEMMs are FP4-fast — softmax conversion and on-chip dependencies dominate
2. **Noncausal inference → Direct-P**: quantize scores straight to FP4 probabilities; avoid round-tripping through higher precision for the probability matrix
3. **Causal training → reuse forward quantization**: instead of re-quantizing in backward, reconstruct P from saved quantized Q/K; gradients flow with FP8 operands
4. **Distributed training → mixed precision floor**: probabilities and values stay FP8 across the cluster; MXFP4 for those tensors is not stable (divergence observed in all tested trajectories)

## Results

- Noncausal forward: up to 2.13× BF16 throughput on NVIDIA GB200
- Causal single-GPU 8B update: up to 1.14× end-to-end speedup with the quantization-reuse backward path
- Distributed training: FP8 probability/value trajectories stable; MXFP4 probability/value diverges in every tested configuration

## Relevance to Our Domain

- **Tensor-core availability ≠ kernel speed**: the core lesson for anyone targeting Blackwell — when you drop precision on GEMMs, re-profile the *rest* of the attention pipeline (softmax, layout conversions, memory dependencies) before expecting proportional gains
- **Quantize-forward-reuse-backward** is a general pattern: if your forward pass already quantizes intermediate tensors, don't pay to dequantize and re-quantize in backward — reuse what you saved
- **The FP8 floor for training**: the divergence result is a concrete data point for mixed-precision policy decisions on Blackwell clusters — probabilities/values at FP4 are not yet safe for matched distributed training
- Pairs with our Windowed-MTP note (serving-side speculative decoding) and B300 field report (multi-node full fine-tuning) as the attention-kernel layer of the stack

## References

- Paper: https://arxiv.org/abs/2609.04105
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2609.04105
