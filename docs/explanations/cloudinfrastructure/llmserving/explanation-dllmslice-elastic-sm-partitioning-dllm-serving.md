---
title: 'dLLMSlice: Elastic SM Partitioning and Layer-Preemptible Refresh for Diffusion
  LLM Serving'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: dLLMSlice: Elastic SM Partitioning and Layer-Preemptible Refresh for
  Diffusion (arXiv:2612.13541)'
source_url: https://arxiv.org/abs/2612.13541
date: 2026-12-09
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# dLLMSlice: Elastic SM Partitioning and Layer-Preemptible Refresh for Diffusion LLM Serving

## Overview

Diffusion LLMs (dLLMs) generate text through iterative token refinement. With block-wise key-value (KV) caching, inference alternates between expensive **full-context Refresh** operations and lightweight **Reuse** steps. Existing serving systems share a GPU *temporally* between these phases, so Reuse steps stall behind long Refreshes. Spatial isolation mitigates the blocking, but **non-preemptible** Refresh execution limits idle resource reclamation and delays higher-priority Refreshes. dLLMSlice is a serving system enabling **elastic spatial GPU sharing between Refresh and Reuse**.

**Authors**: Mona Moghadampanah, Adib Rezaei Shahmirzadi, Farhana Amin, Dimitrios S. Nikolopoulos. arXiv:2612.13541, submitted 8 Dec 2026, cs.DC.

## Problem Statement

1. dLLM serving with block-wise KV caching oscillates between compute-bound Refresh (full-context recompute of a block) and bandwidth-bound Reuse (incremental steps) — temporally multiplexing them on one GPU makes Reuse wait behind long Refreshes.
2. Static spatial isolation (e.g., MIG/MPS-style splits) prevents stalls but wastes SMs, because a non-preemptible Refresh cannot release its SMs mid-execution.
3. Higher-priority Refreshes cannot be served promptly when lower-priority work holds a spatial partition.

## Technical Approach

- **LayerRefresh** (key mechanism): executes a Refresh **one Transformer layer at a time**, enabling preemption and SM reallocation *without recomputing completed layers*. Either phase (Refresh or Reuse) can reclaim idle SMs.
- **Elastic SM partitioning**: the spatial split between Refresh and Reuse is not static — idle SMs are reassigned on the fly at layer boundaries.
- **Work-aware scheduler**: prioritizes Refreshes by *estimated remaining work across output blocks*, with **wait-based priority promotion** to bound starvation.
- Layer-granular execution introduces **no additional approximations**: at most **0.2% overhead** in isolated Refresh measurements, and **bitwise-identical logits** in verification runs.

## Results

Evaluated on **LLaDA-8B and Dream-7B across three workloads on an NVIDIA A100**, plus LLaDA-8B on an **L40S**, against **Sangam** as baseline:
- At 80% latency-SLO attainment, serving capacity improves over Sangam by **7–30%** (A100) and **5–30%** (L40S); up to **30%** over a work-aware Sangam variant.
- Under high load on the A100, goodput improves **15–45%** over Sangam; tail-latency increases at most 3% on two workloads and up to 19% on long-context summarization (reducible by tuning priority promotion).
- By increasing serving capacity per GPU, dLLMSlice can reduce GPU requirements for HPC facilities by **up to 23%** vs Sangam (assuming linear scaling across independent replicas).

## Relevance to Our Domain

GPU consolidation (mixing latency-critical and throughput work in one accelerator) is the cost lever for LLM serving fleets. dLLMSlice's contribution to the GPU-partitioning story is the **preemption granularity insight**: making the big phase preemptible at a natural computation boundary (transformer layer) is what turns static spatial isolation into elastic sharing — the same pattern as DuetServe (adaptive prefill/decode SM multiplexing for AR-LLMs) and GC-MoE (green-context dispatch/compute splits). Note it uses generic spatial multiplexing with layer-boundary preemption rather than naming CUDA green contexts as the enforcement primitive.

## References
- Paper: https://arxiv.org/abs/2612.13541
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.13541
- Related in vault: vLLM Semi-PD, PagedAttention
