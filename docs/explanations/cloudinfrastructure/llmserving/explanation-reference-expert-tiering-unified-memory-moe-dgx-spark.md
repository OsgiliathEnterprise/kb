---
title: 'Expert Tiering on Unified Memory: Running a 188 GB Mixture-of-Experts Model
  on a 128 GB GPU Workstation'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: Expert Tiering on Unified Memory: Running a 188 GB Mixture-of-Experts
  Model (arXiv:2612.15161)'
source_url: https://arxiv.org/abs/2612.15161
date: 2026-12-10
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# Expert Tiering on Unified Memory: Running a 188 GB Mixture-of-Experts Model on a 128 GB GPU Workstation

## Overview
Nishiuchi & Ohta (Hiromu Nishiuchi, Tazro Ohta; arXiv 2612.15161, submitted 2026-12-09; code at github.com/dsc-chiba-u/uma-moe, Zenodo DOI 10.5281/zenodo.24486237; submitted to IEEE TPDS) show how to decode an 8-bit, 188 GB MoE model (Qwen3.8-Flash-Next) on a DGX Spark with only 128 GB of unified memory, by implementing a **single-copy expert tier** in the Strata inference engine. Because each token routes to only a fraction of experts, the trick is to keep ~60% of experts resident and stream missing experts directly from SSD into registered host slots — without a second DRAM copy and without stalling the GPU.

## Problem Statement
On unified-memory workstations the CPU and GPU contend for the same DRAM bandwidth, and a duplicated expert evicts another resident one. Naïve SSD fetching for routed-but-missing experts leaves the GPU idle; llama.cpp's CPU fallback and plain offloading both collapse throughput.

## Key Contribution
- **Single-copy expert tier**: during decoding, each cached expert occupies exactly one DRAM location while the GPU computes every routed expert.
- **Unbuffered SSD reads** into registered host slots that the GPU reads in place, overlapped with GPU computation of the layer's resident experts.
- **Speculative prefetch**: next-layer routing prediction starts expert reads one layer early.
- Fixes a Strata verification-window limit that sent MTP-missed experts to the CPU; characterizes GB10 memory paths and the routing locality that bounds expert-cache effectiveness.

## Measured Numbers (lookup table)
| Configuration | Throughput | Memory |
|---|---|---|
| Expert tier, 60% experts resident, MTP drafts on | **30.0 tok/s** | 82 GiB |
| Expert tier, MTP drafts off | 17.6 tok/s | — |
| Fastest exact Strata 0.2.6 (forced unbuffered reads), MTP on | 11.6 tok/s | 86 GiB |
| Same Strata config, MTP off | 10.2 tok/s | — |
| llama.cpp, all experts on CPU, with MTP | 8.8 tok/s | — |
| llama.cpp CPU, no MTP | 5.2 tok/s | — |

**Determinism check**: across six prompts run twice, all six tier configurations produced output strings identical to the 45%-resident, drafts-disabled run — expert residency level did not change outputs.

## Technical Approach
The tier co-designs three mechanisms: (1) residency policy fixing ~60% of experts in DRAM; (2) a zero-copy I/O path (unbuffered reads → pinned host slots → in-place GPU access) that avoids the DRAM double-buffering that steals bandwidth on unified-memory chips; (3) one-layer-early routing prediction so SSD latency hides behind current-layer compute. Multi-token prediction drafts raise tolerance for missing-expert latency because more tokens amortize each routing stall.

## Relevance to Our Domain
Complements our existing MoE offloading notes (MoE-CORE, GC-MoE, Broadcast-Don't-Replicate) with the **unified-memory / GB10 workstation** corner of the design space: a concrete recipe and measurement baseline for serving >180 GB MoE models on 128 GB machines — directly applicable to homelab and edge inference planning.

## References
- Paper: https://arxiv.org/abs/2612.15161
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.15161
- Related in vault: `reference-moe-core-expert-offloading-residency.md`, `explanation-broadcast-dont-replicate-moe-serving.md`
