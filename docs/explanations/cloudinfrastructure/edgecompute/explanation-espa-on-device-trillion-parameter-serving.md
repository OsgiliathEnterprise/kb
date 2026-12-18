---
title: ESPA — Serving 1.6T-Parameter Models on a 24GB Laptop via Memory Decoupling
diataxis: Explanation
domain: cloud-infrastructure
topic: edge-compute
source: 'arXiv: ESPA: Decoupled Adaptive Sparse Attention for On-Device Personal Assistants
  (arXiv:2612.29160)'
source_url: https://arxiv.org/abs/2612.29160
date: 2026-12-18
keywords:
- knowledge-base
- edge-compute
- cloud-infrastructure
- explanations
---
# ESPA — How a 1.6T-Parameter Assistant Fits a 24 GB Laptop

## Overview
Liu, Zhang, Wu, Gao, Zhang and Xie target a concrete artifact: a **personal on-device assistant** that reads the user's real documents and runs tools locally (privacy-preserving, offline-capable), at model scales (hundreds of billions to trillions of parameters) that no existing local system supports. ESPA is their serving engine built on one observation: in long-document interactive use, **active token chunks and expert weight access fluctuate together**, so compute and memory hierarchy can be co-scheduled instead of each optimized separately.

## Problem Statement
On-device serving fights a three-way battle: model capacity, KV/context management, and the bandwidth of heterogeneous memory hierarchies (VRAM → RAM → storage). Existing local stacks (llama.cpp/llamafile, MLX, MLC-LLM) maximize single-token throughput for models that *fit*, and collapse (swapping, cache misses, memory exhaustion) at multi-hundred-billion scales; prior sparse-attention work optimizes per-token computation in isolation, ignoring memory-system dynamics.

## Key Contribution — Three Tightly Coupled Mechanisms
1. **LUMI hierarchical expert cache** — keeps MoE experts tiered across the memory hierarchy with eviction/reuse designed to preserve **bit-exact inference** even when weights live beyond the device's own memory. This is what lets a **1.6T-parameter model run on a 24 GB consumer GPU laptop** and a **748B model on a 12 GB smartphone** — **2.1×/16× larger** than the strongest prior local systems at those device classes.
2. **Log-Structured Context** — append-style, incrementally reused context-cache management that eliminates redundant re-processing across turns of long-document sessions; follow-up-query **TTFT drops from ~3 s to sub-0.1 s**.
3. **FusedSearch** — collapses multi-round retrieval (the agent tool-call loop over local corpora) into **one bounded operation**, cutting retrieved-text volume by up to **6.3×**; combined with the other two, decode runs up to **15× faster than oMLX**.

## Architecture Notes
Personal-data access is mediated as **user-authorized views over heterogeneous local sources** with sandboxed tool execution — the agent sees task-relevant, permission-scoped content rather than raw filesystem access, which is both a privacy boundary and a context-size control.

## Results Summary
See mechanism-level numbers above: scale records (1.6T @ 24 GB GPU; 748B @ 12 GB phone), 15× decode vs oMLX, 3 s → &lt;0.1 s follow-up TTFT, 6.3× less retrieved text, bit-exactness preserved despite cache tiering.

## Relevance to Our Domain
The same memory-decoupling pattern (tiered expert cache + log-structured context + fused retrieval ops) is directly relevant to self-hosted LLM serving where GPU memory is the scarce resource — it refracts classic serving concerns (KV cache, batching) into a memory-hierarchy scheduling problem. It also shows the agent-loop cost (multi-round retrieval) as a first-class optimization target.

## References
- Paper: https://arxiv.org/abs/2612.29160
- Systems cited as baselines: llama.cpp/llamafile, MLX, MLC-LLM, oMLX, FastSwitch.
- Related vault notes: cloud-infrastructure/llm-serving topic (prefix caching, admission control).
