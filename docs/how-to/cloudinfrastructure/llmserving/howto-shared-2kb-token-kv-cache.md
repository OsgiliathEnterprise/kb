---
title: 'The 2KB Token: Attending Directly to a Shared Cross-Layer KV Cache'
diataxis: How-to Guide
domain: cloud-infrastructure
topic: llm-serving
source: arXiv (2612.40502)
source_url: https://arxiv.org/abs/2612.40502
date: '2026-12-24'
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- how-to
---
# The 2KB Token: Attending Directly to a Shared Cross-Layer KV Cache

## Overview
The paper compresses the keys and values of one token across all transformer layers into a single shared 2 KB int4 code. A fused Triton kernel attends to that code directly instead of reconstructing full bf16 keys and values for every layer. Model weights remain frozen; only a lightweight linear encoder and decoder are trained offline.

## Problem Statement
Long-context inference is memory-bound by the KV cache. For Qwen3-4B, one token in bf16 requires about 147 KB, so a 24 GB GPU can run out of memory with only four concurrent 32k-token sequences. Repeating full per-layer K/V storage also increases memory traffic during decoding.

## Key Contribution
- A shared per-token code compresses cross-layer K/V by 64–72× into 2 KB int4.
- Each layer reads a depth-local cyclic slice of the code through a fused Triton attention kernel, without unpacking K/V back to bf16.
- The authors report 2.67× lower per-layer memory traffic than bf16 with zero approximation in this direct-attention design.
- A lightweight linear encoder/decoder is trained offline by self-distilled KL healing while all model weights stay frozen.

## Procedure
1. Train the lightweight linear encoder and decoder offline with the target model weights frozen.
2. Store one 2 KB int4 code per token, shared across layers, rather than materializing full bf16 K/V at every layer.
3. In the fused Triton kernel, attend directly to the stored code; have each layer read only its depth-local cyclic slice.
4. Optionally compose the representation with SnapKV to reduce the token footprint further.
5. Evaluate LongBench and RULER quality, then measure decoding speed, batch capacity, and peak throughput on the target GPU.

## Results
- The 2 KB token retains 98.8–99.3% of exact bf16 performance on eight LongBench tasks and matches bf16 on 32k RULER needle retrieval.
- Composition with SnapKV reaches 1 KB per token (144× compression) with zero reported accuracy drop.
- On one 24 GB L4, decoding is 7.9–9.0× faster than reconstructing K/V per layer at matched batch sizes.
- The representation unlocks 21–32× larger batches, up to 64 concurrent 32k sequences (over 2M cached tokens), and 2.0–5.25× higher peak throughput.

## Relevance to Our Domain
This note supports long-context LLM serving and KV-cache optimization. The important design distinction is direct attention over a compact shared code, not compression followed by full bf16 reconstruction; the reported gains are specific to the evaluated models and L4 setup.

## References
- Paper: https://arxiv.org/abs/2612.40502
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.40502?fields=title,citationCount,year (citation check unavailable during this run)
