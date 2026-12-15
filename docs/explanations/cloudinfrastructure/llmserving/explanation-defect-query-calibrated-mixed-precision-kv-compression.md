---
title: DEFECT — Differentiated Bit-Width KV Cache Compression (Spec Sheet)
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: arXiv
source_url: https://arxiv.org/abs/2612.22714
date: 2026-12-15
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# DEFECT — Differentiated Bit-Width KV Cache Compression

## Overview
DEFECT is a KV-cache compression scheme that abandons the "one bit-width fits all layers" assumption. Instead of quantizing the entire key/value cache at a uniform precision, it measures how sensitive each layer is and allocates bits accordingly via an integer linear program, under a fixed average-bit budget. It is the natural successor to uniform quantizers such as KVQuant (which keeps every layer at the same precision) and sits alongside complementary approaches such as CODA's lossless offloading.

## Problem Statement
Quantization-based KV compression prior to this work used a uniform bit-width across layers, ignoring the fact that attention layers contribute very unequally to output quality. Uniform budgets either waste bits on insensitive layers or destroy accuracy in sensitive ones.

## Key Contributions
- **Per-layer sensitivity signal**: a dedicated estimation mechanism that scores layer sensitivity using attention-score behaviour and value-vector norms.
- **Optimal bit allocation as ILP**: the per-layer bit-width assignment under a global average-bit constraint is formulated and solved as an integer linear programming problem.
- **Two-stage mixed-precision quantizer**: a quantization pipeline that actually realizes the heterogeneous per-layer bit-widths produced by the allocator.

## Technical Approach
1. Profile the model: estimate, per layer, how much the attention scores and value norms influence final output quality.
2. Feed those sensitivities into an ILP whose decision variables are per-layer bit-widths and whose constraint is the target average bit-width (the memory budget).
3. Apply the two-stage mixed-precision quantizer to instantiate the cache at the allocated precisions.

## Results
| Item | Value |
|------|-------|
| Benchmark | LongBench |
| Model | Qwen3-8B |
| Average KV precision | 2.815 bits |
| Accuracy vs BF16 baseline | near-lossless at ~2.8 bits |
| vs KVQuant (uniform quantization) | outperforms at comparable budgets |

## Relevance to Our Domain
KV-cache memory is the dominant scaling bottleneck for long-context serving. Layer-differentiated quantization gives inference platform teams a concrete, spec-grade alternative to uniform KVQuant-style compression: the same GPU memory now buys a longer effective context window. Pairs well with the KB's existing notes on lossless KV offloading (CODA) and proactive KV eviction (KV-Cheese).

## See Also
- `explanation-coda-lossless-kv-cache-offloading.md` (same topic directory)
- `explanation-kv-cheese-proactive-learned-kv-eviction.md` (ai-infrastructure / agent-infrastructure)

## References
- Paper: https://arxiv.org/abs/2612.22714
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.22714
