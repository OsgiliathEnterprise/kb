---
title: 'Ferry: Coordinated Expert Movement in Lossless Batched MoE Offloading'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: Ferry: Coordinated Expert Movement in Lossless Batched MoE Offloading
  (arXiv:2612.14885)'
source_url: https://arxiv.org/abs/2612.14885
date: 2026-12-14
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# Ferry: Coordinated Expert Movement in Lossless Batched MoE Offloading — System Reference

## Overview
Tang, Fei, Ji, Wang, Zhao, Zhang, Liu & Chen (arXiv:2612.14885, submitted 2026-12-09, 19 pp.) present **Ferry**, a **lossless** MoE offloading system that coordinates expert movement (caching, prefetching, transport) to minimise exposed PCIe transfer time at batch sizes 1–32.

## The Batching Backfire for MoE
Batching amortises weight transfers when offloading dense LLMs, but for mixture-of-experts models it can *backfire*: requests in a batch activate **different experts**, so a larger batch may require more experts than the GPU cache can hold and more PCIe transfers than computation can hide. Fixing these bottlenecks in isolation fails — better caching leaves fewer reliable prefetch candidates, while shorter transfers let more prefetches fit in the compute–transfer overlap window. Hence the need for *coordination*.

## Architecture: three integrated components
| Component | Mechanism |
|---|---|
| **Lookahead cache** | Combines decayed access history with next-step forecasts from an expert activation predictor to retain experts with high near-term demand |
| **Window-aware prefetcher** | Measures the compute–transfer overlap window online and adjusts prefetch depth to maximise expected latency savings |
| **Expert transport pipeline** | Overlaps transfers of **losslessly compressed** weights with GPU-side decompression |

Supporting infrastructure: expert activation predictor + shared GPU frame pool. "Lossless" means no quantisation/approximation of expert weights — compression is on the transport path only.

## Component Names & Mechanics (deep dive)
The three components have names and precise formulations:
- **LADL** (Lookahead Decayed LFU caching): keeps per-expert scores with temporal decay (`s_e ← γ·s_e + increment`), weights prefill updates by prompt-token activation frequency, and combines decayed history with a cross-step forecast (`q_e = 1 − Π(1 − p_i,e)`) to pick the resident set. Decouples fetching from retention: misses load into transient frames, and one retention decision is made over `R ∪ A` once weights are ready — avoiding cache flush when a batch activates more experts than fit.
- **WARP** (Window-Aware Rank-Prioritized prefetching): ranks predicted candidates *before* cache filtering (by vote count, max softmax prob, ID), then selects prefetch depth D* by comparing only depths m = ⌊W/T_e⌋ and m+1 — prefetch one more expert iff the candidate's activation probability exceeds the window overrun fraction. Overlap window W, per-expert transfer time T_e, and per-rank probabilities are all estimated **online** (CUDA events + EMA + discounted Beta posteriors), with skipped candidates still labelled to avoid selection bias.
- **LCET** (Lossless Compressed Expert Transport): layer-wise Huffman coding of BF16 exponent streams with a top-K symbol set + escape symbol, a layer-shared LUT within one thread block's shared memory, and pipelined CUDA streams so the next expert's transfer hides the previous one's GPU decompression. Bit-for-bit weight restoration; expert selection/gating left to the original router.

## Batch-Size Dynamics (the interesting failure mode)
Batch scaling depends on how fast the active-expert set grows: Switch (1 expert/token) reaches only ~9.7 active experts/layer at B=32 (fits its 32-slot cache) → 13.2× throughput gain from B=1→32; Mixtral saturates at 8 experts/layer → 7.8×; **Qwen3-30B-A3B (8-of-128 routing) explodes from 8 to 92.1 active experts/layer at B=32**, far beyond cache capacity — there, a larger batch can *reduce* throughput, and llama.cpp's cache hit rate collapses from 77.8% to 0.6%. On the A40 (64 slots/layer) Qwen3 scales fine. One TTFT exception: Mixtral on A40 at B=32, where DeepSpeed/vLLM beat Ferry because they overlap prefill transfers that Ferry fetches synchronously.

## Ablations & Hybrid Comparison
- Full system = 1.61–2.77× the stripped "Base" (per-layer cache + LRU on-demand). LCET alone gives a batch-insensitive 1.23–1.38× (lossless ⇒ every transfer cheaper by the same fraction).
- Prefetching and compression **supercompose**: WARP+LCET exceeded the product of standalone speedups in 3 of 4 settings.
- vs **KTransformers** (CPU-GPU hybrid, executes nonresident experts on CPU): Ferry on EPYC 7742 delivers 1.94–3.52× its decode throughput; even against KTransformers on an AVX-512/AMX Xeon Gold 6430, Ferry on EPYC wins 1.06–3.95×, and cuts TTFT 62.8–82.8% with GPU prefill.
- Hyperparameters fixed across models: λ=0.6, γ=0.9, β=10. Predictor trained on ShareGPT generalises to WildChat/XSum and 2048-token outputs.


## Benchmarks & Results
- **Models**: SwitchTransformer-large-128, Qwen3-30B-A3B, Mixtral-8x7B
- **Hardware**: RTX 4090D and A40; batch sizes 1–32
- **Baselines**: vLLM, llama.cpp, DeepSpeed, MoE-Infinity, Diff-MoE (fastest baseline taken)
- **Decode throughput**: **1.18–2.95×** the fastest baseline
- **Time-to-first-token**: **−34.0% average** vs the lowest-latency baseline

## When to Use
Single-node MoE serving where model weights exceed GPU memory and offloading is unavoidable, especially mid-batch (8–32) where expert-diversity pressure peaks. If lossy compression is acceptable, quantised offloading baselines may still win on raw bandwidth; Ferry is the reference point for the *lossless* regime.

## References
- Paper: https://arxiv.org/abs/2612.14885
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.14885
