---
title: 'Sieve: Adaptive Late Materialization of FP8 KV for Sparse-Attention Prefill'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: Sieve: Adaptive Late Materialization of FP8 KV for Sparse-Attention
  Prefill (arXiv:2612.11674)'
source_url: https://arxiv.org/abs/2612.11674
date: 2026-12-07
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# Sieve: Adaptive Late Materialization of FP8 KV for Sparse-Attention Prefill

## Overview
Sieve is a sparse-attention operator for agentic LLM serving that reads an **FP8 KV cache** but computes attention in **BF16**, converting only the KV entries a request actually reads — *after* the indexer has selected them — and hiding the conversion inside the attention kernel. The design borrows the late-materialization idea from column stores and makes it work per request, on the GPU.

## Problem Statement
In agentic serving, most prefills append a short run of new tokens to a long, mostly cached context. Sparse attention bounds per-query work, and an FP8 KV cache holds nearly 2× the tokens of a BF16 cache — but to preserve accuracy the attention math still runs in BF16, so every FP8 entry read must first be converted. Existing strategies fit neither regime cleanly:
- **Whole-context conversion** before attention: right for fresh prefills, wasteful for appends.
- **Per-selected-entry conversion** per query: right for decode, redundant for appends.

The append workload has a specific profile: an append of up to **2K tokens** reads only **5–31%** of a **64K–208K-token** context, and each read entry is selected by only **~11 of its queries** — so converting the whole context overshoots, and converting per query duplicates work.

## Design Specification (lookup table)
| Aspect | Sieve's choice |
|---|---|
| Storage format | FP8 KV cache (~2× token capacity vs BF16) |
| Compute format | BF16 attention (accuracy preserved) |
| Conversion granularity | Union of indexer-selected entries, converted **once per request** (late materialization) |
| Conversion placement | Dedicated warp group inside a **persistent attention kernel** (hidden under attention compute) |
| Output buffer | Fixed-size materialization buffer |
| Block residency | Results computed with any number of resident blocks |
| Adaptivity | Per request, on the GPU: convert the union of selections **or** the whole context |
| Numerics | Output **bitwise identical** to whole-context conversion |

## Results
On prefill steps of a replayed agentic trace on datacenter GPUs (8-GPU node, CUDA-graph replay, median of 30 rounds; Hy4 attention layers, 64 query heads/GPU, k=2048, 8-way context parallelism):
- **1.43× faster** than whole-context conversion followed by FlashMLA on the **56% of steps containing only appends**.
- **1.32× faster on average** across all prefill steps.
- By step type: **1.56×** short-append, **1.42×** long-append, **1.29×** fresh steps; faster than Whole+FlashMLA on all but one trace step.
- Best cases: **3.2×** on 256-token appends to 208K contexts (where most trace requests lie), **5.1×** at 400K contexts; median **1.31×** over the request space.
- **1.96× faster than per-query conversion**; writes a median of only **22%** of the bytes whole-context conversion does.
- Ablation: dedup and fusion help only *together* — either alone is slower than whole-context conversion with the same kernel; without union mode, short-append steps take 2.6× as long. Per-request mode choice even beats an oracle per-step choice (which takes 1.5% more time).

## Under the Hood (from the paper's design sections)
- **KV layout (DSA/MLA convention)**: each token is a 576-dim latent (512 NoPE + 64 RoPE); FP8 storage = E4M3 with one FP32 scale per 128 values for NoPE, RoPE kept BF16 → 656 B vs 1152 B per entry → **1.76× tokens per byte** (≈2× capacity claim).
- **Append read-set statistics**: adjacent queries share **61%** of selections (vs 1.6% for random sets); queries 2K tokens apart still share 19%; appends touch 52–77% of 64-token pages, so page-granular conversion still overshoots 3–6×. Whole-context conversion wastes 3–20× and eats ~half the attention call on short-append steps.
- **Two-level adaptive policy**: host-side batch dispatch (skip planner when κ ≤ κ₀ + αN, with κ₀ = 250K positions, α = 20/query) then GPU per-request rules: (1) union mode if nk &lt; L̄; (2) extent mode if nk ≥ 32·L̄; (3) else estimate coverage ρ̂ from **4 sampled queries** via a 2^18-bit bitmap + linear counting, extrapolated with exponent β = 0.35; extent if ρ̂ ≥ 0.9.
- **Fused kernel**: a fourth warp group (converters) joins the warp-specialized persistent kernel (512 threads/block), converting FP8→BF16 into a fixed-size ring; attention warps read RoPE directly from cache. Guarantees: bitwise-identical output, CUDA-graph capture (fixed grids/addresses), bounded buffer, **partial residency** (caller can leave SMs free for communication kernels). Planning the two CP segments of a request as one unit converts a third fewer entries.
- **Integration**: replaces vLLM's gather-and-convert + BF16 sparse kernels in the context-parallel prefill path; one shared workspace per GPU.

## Relevance to Our Domain
Fills the append-heavy, cache-warm end of our LLM-serving coverage (alongside our XPool, IndexServe, and sparse-attention notes). The quantified append profile (5–31% read fraction, ~11 queries per read entry) is a reusable sizing fact for any FP8-KV + sparse-attention design, and the bitwise-identical-to-whole-context property makes Sieve a drop-in with a clean correctness contract.

## References
- Paper: https://arxiv.org/abs/2612.11674
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.11674
- FlashMLA (baseline kernel): https://github.com/vllm-project/FlashMLA
- vLLM FP8 sparse MLA backend (the kernels Sieve replaces): https://docs.vllm.ai/en/stable/api/vllm/v1/attention/backends/mla/flashmla_sparse/
