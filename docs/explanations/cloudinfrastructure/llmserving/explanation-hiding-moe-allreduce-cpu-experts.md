---
title: 'Hiding the MoE All-Reduce Behind the CPU Experts: Early Reduction for Multi-GPU
  Tensor-Parallel Hybrid Inference'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: arXiv (2612.28329)
source_url: https://arxiv.org/abs/2612.28329
date: 2026-12-20
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# Hiding the MoE All-Reduce Behind the CPU Experts

## Overview
Hybrid CPU–GPU inference serves Mixture-of-Experts models too large for GPU memory by executing some experts on the host. Combined with tensor parallelism, this creates a serial dependency: one GPU adds the CPU experts' output to its partial result *before* the all-reduce across GPUs, so the collective stalls waiting for the slowest party — the CPU — which dominates small-batch decode. This paper removes that stall by reordering the reduction ("early reduction") without changing the layer's mathematical function, and is the first such treatment in hybrid MoE serving.

## Problem Statement
In tensor-parallel hybrid MoE decoding, all-reduce latency is inflated by the CPU expert path because the collective is issued after the CPU contribution is merged. Prior hybrid systems either accept the stall or abandon the configuration; no known system takes the CPU off the critical path while preserving layer semantics.

## Key Contribution
- **Early reduction**: all-reduce the GPU partials *first*, while the CPU experts still run; the host then writes the CPU output plus a completion word directly into each GPU's memory, where each GPU waits on the word and adds the contribution. The entire decode step still records into a single CUDA device graph.
- An **adaptive switch** that falls back to the conventional ordering for large batches, where the overlap no longer pays off.
- Measured gains on commodity Intel hardware: with **SGLang on four Intel Arc Pro B60 GPUs**, serving **Qwen3-235B-A22B in FP8** (40 of 128 experts per layer on GPU, recorded expert choices replayed for arm parity), time-per-output-token at **batch 1 drops 3.6 %**, recovering **92 % of the MoE all-reduce's cost**; batch-2 and batch-4 steps shorten 2.5 % and 1.5 %; with 24 GPU experts and the model's native routing, −3.2 %.
- For **Qwen3-30B-A3B** (24 of 128 experts on four GPUs, emulated split) on two Xeon hosts: token time −4.3 % and −5.9 % outside the CPU expert step. Microbenchmark on 2–6 GPUs: **7.4–15.1 µs saved per MoE layer per token**; by contrast, broadcasting the CPU output between GPUs saves nothing.
- Honest reporting: at 0.5 req/s serving, median inter-token latency improves 5.3 % (4.5–6.4 % over three rounds) but the **99th percentile gets *worse*** by a median 3.8 % for an unexplained reason; GSM8K scores are unchanged within run resolution.

## Technical Approach
The reordering is legal because the CPU contribution is associative with the reduced GPU partial: reducing GPU partials early overlaps the collective with CPU expert execution, and a memory-side completion-word protocol hands the CPU result back without a second collective. Everything stays capturable in one device graph, preserving launch efficiency.

## Results
Up to 3.6 % batch-1 token-time reduction on a 235B MoE (92 % of all-reduce cost recovered), 7.4–15.1 µs per-layer microbenchmark savings, with a disclosed tail-latency regression. 31 pages, 4 figures, 26 tables.

## Relevance to Our Domain
Extends our hybrid/offloaded serving coverage (KTransformers lineage, GPU compute notes) with a scheduling-level fix for the CPU straggler problem in tensor-parallel MoE decode. The completion-word writeback pattern and the honest p99 regression are useful priors for anyone building heterogeneous serving stacks on non-NVIDIA GPUs (Intel Arc here).

## References
- Paper: https://arxiv.org/abs/2612.28329 (Siju Samuel — Intel Corporation; v1 submitted 2026-12-17; cs.DC/cs.LG/cs.PF; DOI 10.48550/arXiv.2612.28329)
- Verified against arXiv abstract — all headline numbers reproduced exactly (3.6 % / 92 % / 2.5 % / 1.5 % / 3.2 % / 4.3 % / 5.9 % / 7.4–15.1 µs / p50 +5.3 % with p99 −3.8 % / GSM8K unchanged), 2026-12-20 (KB Zookeeper enrichment)
- Code: https://github.com/siju-samuel/sglang/tree/siju/xpu-kt-early-reduction
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.28329
- Related: [[explanation-mixhq-hybrid-quantization-llm-inference]], [[explanation-gpu-thermal-throttling-agentic-workloads]]
