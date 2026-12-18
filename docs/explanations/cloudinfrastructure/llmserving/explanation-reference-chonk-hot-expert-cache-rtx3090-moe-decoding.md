---
title: chonk.cpp — Hot-Expert CUDA Cache + Async PCIe Prefetch for 95B MoE Decoding
  on a Single RTX 3090
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: HackerNews
source_url: https://github.com/V3sr/chonk.cpp
date: 2026-12-18
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# chonk.cpp — Hot-Expert CUDA Cache + Async PCIe Prefetch for 95B MoE Decoding on a Single RTX 3090

**chonk.cpp** is a patched `llama.cpp` fork that runs **Mistral 5 Nano (95B-A7B)** — a Nemotron-style MoE with 56 routed experts — at **107.9 tok/s median decode** (128 tokens after a 4,096-token prompt) on a **single 24 GB RTX 3090**, with prefill at 576 tok/s. Stock `llama.cpp` on the same box managed 28.0 tok/s cold on a short prompt; chonk.cpp reached 93.1 cold / 99.4 warm — a 3.3x–3.6x speedup. The key question it answers: *how far can consumer hardware be pushed for large MoE models by treating the PCIe bus as a schedulable resource rather than a bottleneck?*

## How the model fits in 24 GB

| Component | Placement | Size |
| --- | --- | --- |
| Q8_0 trunk (attention/shared path) | VRAM | ~5 GiB |
| 56 routed MXFP4 expert tensors | pinned system RAM | 44.6 GiB |
| Hot-expert cache | VRAM | 12,447 MiB |
| MTP-2 draft model (Q3Kout-Q2Kexp GGUF) | VRAM/CPU mix | 1.80 GiB |

Total model is 49.72 GiB; peak dedicated VRAM observed was 21.88 GiB on a 64 GB DDR5 host. Native MXFP4 experts stay resident in host RAM — no on-the-fly requantization.

## The four core techniques

1. **Hot-expert GPU cache.** Frequently routed experts are promoted into a fixed 12.4 GiB VRAM cache (measured cache hit rate: 85.24%). Cache fills stream with `__ldcs` (evict-first loads) and skip hit-only layers.
2. **Router-ahead async PCIe prefetch.** The router selects experts *before* the mixer finishes, so a dedicated CUDA stream fetches missing expert weights over PCIe while the mixer and shared FFN run. Prefetch alone lifted decode from 62.95 → 69.64 tok/s at identical output and identical hit rate.
3. **Compact GDP3 state.** A rectangular `GATED_DELTA_PRODUCT` op with a 24 MiB compact state replaces the bulky recurrent state, and multi-slot snapshot retention makes rollback cheap.
4. **MTP-2 speculative decoding with in-place rollback.** A small draft model proposes 2 tokens; when the target rejects draft tokens, chonk.cpp rolls back the recurrent state *in place* instead of re-running, and draft argmax runs on GPU.

## Ablation evidence (what actually moved the needle)

| Configuration | Cold tok/s | Warm tok/s |
| --- | --: | --: |
| Stock static offload | 28.00 | n/a |
| Compact GDP3 + expert cache | 62.95 | n/a |
| + PCIe prefetch | 69.64 | n/a |
| + Q4_K_M draft with MTP-2 | 68.70 | 71.94 |
| Full: Q3Kout-Q2Kexp draft, MTP-2, rollback, GPU argmax | 93.09 | 99.41 |

Regressions documented are just as instructive: CPU-sharing draft experts at 0.15/0.25 quota cost 8.7/9.2 warm tok/s; moving Q4_K_M draft experts to CPU cost 6.0 cold tok/s; a 32K draft head dropped draft acceptance from 69.48% to 58.55%; MXFP4 draft reuse cost 1.5 warm tok/s. Concurrency pays: 8 simultaneous requests sustain 209.08 tok/s total.

## Output-quality validation methodology

The repo is unusually rigorous about proving the speedups are free:

- **Token identity:** three cold runs matched the BF16 MTP-1 draft reference token-for-token (SHA-256 prefix `a3c1796485c1b8a3`); stock static offload produced a *different* sequence.
- **Distributional drift:** `llama-perplexity --kl-divergence` over 32 WikiText-2 chunks of 512 tokens. Mean KLD 0.0021, perplexity +0.17% vs the official BF16-MXFP4 model, same-top-1 98.1%, log-PPL correlation 99.94%.
- **Receipts:** every benchmark number links to a raw JSON receipt committed in `docs/receipts/` — a reproducible-benchmarking pattern worth copying.

## Upstream contribution strategy

Five standalone patches target `ggml-org/llama.cpp` master (submitted one PR at a time per llama.cpp's new-contributor policy): fp32-tile precision in the 4-head CUDA lightning indexer, CUDA ARGMAX tie-break parity, `__ldcs` streaming MoE cache fills, shortcut-MoE/cache-fill overlap, and the GATED_DELTA_PRODUCT op — plus one stacked compact-rollback follow-up and one held vLLM SM12x patch. Fork-only tuning knobs (`LLAMA_MOE_CACHE_FILL_CTAS`, `LLAMA_MOE_CACHE_BORROW`, `LLAMA_DRAFT_GPU_ARGMAX`, `LLAMA_MOE_CACHE_STATS`) stay in the fork. This "receipts + one-PR-at-a-time + audit matrix" flow is a model for landing perf work into large OSS projects.

## When this pattern applies

- **Good fit:** MoE models with a small active parameter count (A7B of 95B), pinned host RAM ≥ expert footprint, workloads tolerant of a warm/cold distinction.
- **Watch out:** long-context task accuracy is explicitly still open; gains depend on routing predictability — workloads that scatter across all 56 experts will thrash the cache.

Related: [ExpertFetch predictive prefetching](reference-expertfetch-moe-predictive-prefetch-cache.md), [expert tiering on DGX Spark](explanation-reference-expert-tiering-unified-memory-moe-dgx-spark.md), [Ferry coordinated MoE offloading](explanation-reference-ferry-coordinated-moe-offloading.md), [multi-token prediction drafting](explanation-multi-token-prediction-drafting.md).

## References

- [chonk.cpp repository (V3sr/chonk.cpp)](https://github.com/V3sr/chonk.cpp)
- [Companion GGUF weights on Hugging Face (V3sr/NemoChonk-Nano-95B-A7B-chonk-GGUF)](https://huggingface.co/V3sr/NemoChonk-Nano-95B-A7B-chonk-GGUF)
- [llama.cpp upstream PR audit matrix](https://github.com/V3sr/chonk.cpp/blob/main/release_bundle/upstream_prs/UPSTREAM_PR_AUDIT.md)
