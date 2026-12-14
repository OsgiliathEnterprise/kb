---
title: 'OXIL: Three-Tier KV Cache Hierarchy and Metal Engineering on Apple Silicon'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: HackerNews
source_url: https://github.com/zach0028/oxil/blob/main/docs/ARCHITECTURE.md
date: 2026-12-14
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# OXIL: Three-Tier KV Cache Hierarchy and Metal Engineering on Apple Silicon

![OXIL three-tier context caching hierarchy](oxil-three-tier-kv-hierarchy.svg)

## What it is

`oxil` is a low-level Rust + C++20 inference engine written directly over Apple Silicon's `libmlx` for hybrid MoE LLM/VLM architectures (Qwen4-35B-A3B in v0.1). The headline claim: cold-resuming a ~1M-token context from NVMe SSD in ~24 s on a 64 GB M1 Max, versus roughly 17 minutes for a cold prefill (author's own measurements; 500K-token resume measured at 3.29 s to first token). Community leaderboard on the same M1 Max 64 GB (400 GB/s): 89–102 tok/s coding decode, 596–717 tok/s 16K cold prefill, ~125 ms hot turn 2, 4.8 s 9K mid-edit via HYPIC.

The architecture is interesting beyond the vendor numbers: it is a concrete, documented instance of several recent research ideas (EPIC position-independent caching, TurboQuant KV quantization, Quest sparse attention, Leviathan speculative decoding) composed into one working engine.

## Three-tier context caching hierarchy

**Tier 1 — 4-slot LRU `HotSessionPool` (unified RAM).** Up to 4 concurrent conversations/sub-agents live in unified memory under an auto-scaled budget (10% of RAM, clamped 4–32 GiB). Each slot keeps a 4-checkpoint "rewind ring" of tensor-handle snapshots with zero KV copies, giving sub-millisecond in-place `hot_rewind` on cancellation or prompt edits. Ephemeral side calls (≤2048 tokens, e.g. title generation) run as `parked_side` without touching active slots; sub-agents fork from a shared prefix via NVMe `prefix_restore` instead of rewinding the parent. A BLAKE3-keyed `TurnTokenCache` cuts repeated tokenization ~10×.

**Tier 2 — HYPIC non-prefix mid-context caching.** The hybrid model mixes 30 GatedDeltaNet (recurrent linear attention) layers with 10 full sparse attention (QSA) layers. Cached chunks store **Pre-RoPE, position-independent keys** (EPIC "LegoLink"): stitching re-applies RoPE at new global offsets across a coalesced `w = 64` semantic seam. Recurrent GDN state is composed **algebraically** (`S_out = S_in @ M_active + U_active`) instead of recomputed, capturing exact transitions only on long half-life heads. A fail-closed `DriftGuard` probes KV/state drift before committing a stitched suffix and falls back to exact recomputation when drift exceeds calibrated bounds. This is what makes mid-context edits cheap instead of full-prefix recomputation.

**Tier 3 — tiered NVMe SSD LRU persistence.** `.safetensors` chunks stream asynchronously on a background I/O thread (zero wait on the decode path), with zero-copy `mmap` hydration and parallel Blake3 integrity verification; strict `--ssd-max-gb` LRU eviction preserves active session boundaries.

## Memory and attention tricks for 1M tokens on 64 GB

- **TurboQuant4 KV quantization:** orthogonal Walsh-Hadamard rotation (H64) fused with Lloyd-Max 4-bit scalar quantization, in Metal — live KV + QSA index memory drops to **6.20 MB per 1K tokens** (~6.0 GiB for 986K tokens; 43.2 GiB total process RAM).
- **Quest-RoPE 2-level sparse attention:** pooled index blocks grouped into 16-block super-pages with exact min/max bounds (Cauchy-Schwarz upper bound). Exact attention up to 131K tokens, then sparse super-page selection up to ~1.05M tokens, reading ~0.25% of KV per token.

## Speculative decoding and Metal kernel discipline

- **Adaptive dual drafter:** DFlash2 (L=8 block-diffusion drafting) switches to Lightning MTP (k=1) under a bandwidth-invariant policy; checkpoints without an MTP head fall back cleanly to L=1 during low-authorship prose/think bursts.
- **Losslessness is verified, not assumed:** greedy decoding checks bit-for-bit against target argmax (129/129); stochastic decoding uses exact Leviathan rejection sampling (TVD &lt; 0.005 over 200K draws).
- 21 hand-written Metal kernels engineered around AGX microarchitecture — e.g. a single-launch 64-bin histogram GPU Top-K that transfers ~20–80 candidates instead of 248,320 logits, and model-derived boot shader warmup (~110–760 ms) that eliminates first-request JIT stalls.
- Enforced `libmlx` invariants (documented, tested): invoke `gated_delta_update` at native `Hv % 16 == 0` head counts to stay on the fast kernel path; cast scalar constants to `input.dtype()` in bfloat16 ops for bit-exact parity; batch GPU evaluation via `EvalBatch`.
- Engineering hygiene: every source file CI-gated to ≤400 lines, `clippy::pedantic`, zero `unwrap`/`expect`/`panic!` in production code.

## Takeaways

1. Cold-start economics of long contexts is now an **I/O + caching architecture problem** (SSD tier + position-independent caches), not just a prefill-speed problem.
2. Hybrid linear/full-attention models make algebraic state composition possible — mid-context edits cost a seam re-composition, not a full re-prefill.
3. Quantized-KV claims should come with the drift/parity guard story (DriftGuard, TVD bounds) — that is the difference between a demo and an engine.
4. Caveat: v0.1 supports only Qwen4-35B-A3B; all performance figures are the author's own measurements, early-project software.

## References

- Architecture guide: [OXIL ARCHITECTURE.md](https://github.com/zach0028/oxil/blob/main/docs/ARCHITECTURE.md)
- Repository: [zach0028/oxil](https://github.com/zach0028/oxil)
- Community benchmarks (M1 Max leaderboard): [oxil discussion #3](https://github.com/zach0028/oxil/discussions/3)
- Independent write-up with cold-resume figures: [localusecases.com](https://localusecases.com/use-cases/a-custom-rust-and-metal-engine-for-qwen4-35b-a3b-at-1m/)
- Background research: EPIC position-independent context caching; TurboQuant; Quest query-aware sparse attention; Leviathan et al. (2023) speculative decoding
