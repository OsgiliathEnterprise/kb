---
title: 'SieveTok — Stateless Exact GPU Tokenization: Design Parameters and Performance'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: SieveTok: Stateless, Exact GPU Tokenization for Batch and Online Workloads
  (arXiv:2612.28884)'
source_url: https://arxiv.org/abs/2612.28884
date: 2026-12-18
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# SieveTok — Stateless Exact GPU Tokenization: Design Parameters and Numbers

*Editorial note (2026-12-18): re-grounded against the arXiv v1 text after an audit found earlier comparison tables (prior-art baselines, latency tables) unverified.*

## Overview
Zhang and Cao present SieveTok, a **stateless, bit-for-bit exact GPU tokenizer** that serves bulk batches and low-latency requests side by side. It targets the triad production systems need: **exact IDs** (routers and KV caches hash token IDs, so any drift causes prefix-router/KV misses), **corpus-scale throughput**, and **sub-millisecond megabyte prompts** — which existing CPU engines miss (host memory-channel saturation, unbounded per-worker caches) and prior GPU tokenizers miss (altered regex splitting or lockstep-warp slowdowns).

## Two Core Observations
1. **>90% of regex-split pieces are already single-vocabulary tokens** resolvable in one lookup.
2. **Skipping merges makes the GPU tokenize ~3× faster than PCIe can feed it**, leaving two-thirds of SMs free for online requests.

## Architecture
- **Bit-parallel regex masks** split text.
- Hits resolve in **one offline-verified L2 lookup** (no persistent device hash table).
- Misses are **deduplicated per batch** and merged by **length-grouped warps**.
- **Feed-idle SMs are harvested into request lanes**, isolated across SMs, work queues and copy engines — batch and online traffic co-reside without interference.

## Verified Performance Numbers
| Claim | Value |
|-------|-------|
| Exactness | bit-for-bit match with reference IDs across **six BPE families** (vs Hugging Face tokenizers 0.22.2) |
| Kernel bandwidth | **>100 GB/s** on modern GPUs; **13.5–19.5×** faster than the prior exact GPU kernel across seven GPU models |
| Latency | sub-millisecond median up to **1 MiB** prompts |
| Host-to-host (8-GPU server) | **195–326 GB/s = 42–71 billion tokens/s**, 8.1–13.5× a 128-core dual-EPYC 7763 CPU node |
| Online lanes | **~40,000 4 KiB requests/s** at sub-ms p99 on one GPU beside a full-rate batch stream |
| Host memory traffic | ~1.9 B/B input vs 7–10 B/B on cold CPU runs |
| Energy | GPU boards 6.8–7.7× below the CPU node's 33.5 J/GB single-call package |
| Hardware tested | H200, GH200, RTX 4090, A100, A40 + dual-EPYC 7763 (128-core) CPU nodes |

## Applicability Notes
- Choose when: token IDs feed prefix-aware routers / token-indexed KV caches (exactness is non-negotiable), megabyte-prompt latency matters, or you must co-serve batch tokenization with online requests on GPUs already saturated by inference.
- The stateless design (no persistent device-side tables) removes a class of multi-process/lifecycle bugs from GPU-side tokenizer deployments.

## Relevance to Our Domain
Tokenization cost matters in our gateway/routing layer where token counting gates KV-cache reuse and cost metering ([[reference-v3a-kv-cache-memory-budget-architecture]]). The host-memory-traffic and request-lane numbers are the practical sizing inputs for putting tokenization on GPUs next to serving.

## References
- Paper: https://arxiv.org/abs/2612.28884
- Related: how-to-prefix-cache-thrashing-admission-control
