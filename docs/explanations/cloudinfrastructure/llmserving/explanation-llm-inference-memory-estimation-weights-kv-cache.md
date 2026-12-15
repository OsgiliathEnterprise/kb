---
title: 'Back-of-the-Envelope LLM Inference Memory: Weights and KV Cache Arithmetic'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: HackerNews
source_url: https://sebastianraschka.com/llm-architecture-gallery/memory-calculator/
date: 2026-12-15
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# Back-of-the-Envelope LLM Inference Memory: Weights and KV Cache Arithmetic

Two equations govern whether a model fits on your GPU at a given context length and batch size:

```
Weight bytes    = parameter count × weight bits ÷ 8
KV-cache bytes  = cached elements per token × context tokens × batch size × cache bits ÷ 8
```

Sebastian Raschka's [LLM Memory Calculator](https://sebastianraschka.com/llm-architecture-gallery/memory-calculator/) makes both terms interactive; this note captures the underlying arithmetic and the traps it exposes.

## GB vs GiB is not a rounding error

Qwen3 8B in BF16: 8 B params × 2 bytes = **16 GB**. Switch the display to GiB and it drops to **14.90** — because 1 GB = 10⁹ bytes but 1 GiB = 2³⁰ bytes. 16 × 10⁹ ÷ 2³⁰ ≈ 14.90. Capacity claims that mix the units can differ by ~7%.

## KV-cache elements per token: where GQA shows up

For a single 32K sequence in Qwen3 8B, each KV tensor has shape `(1, 8, 32768, 128)`. The `8` looks wrong given Qwen3 8B has **32 query heads** — but with grouped-query attention (GQA) every 4 query heads share one key/value set, so you store `32 ÷ 4 = 8` KV heads.

Per token: 8 KV heads × 128 head-dim = 1,024 entries in `cache_k` and the same in `cache_v`; across 36 transformer blocks: **36 × 2 × 1,024 = 73,728 cached elements per token**. In BF16 that's 147,456 bytes ≈ 144 KiB/token; with an 8-bit KV cache it halves to 72 KiB/token.

Worked example — Qwen3 8B, 32K context, batch 1, BF16 cache:

```
73,728 × 32,768 × 1 × 16 ÷ 8 = 4,831,838,208 bytes ≈ 4.5 GiB KV cache
+ 14.90 GiB weights = 19.40 GiB total
```

Context-vs-batch equivalence falls out for free: a 4K prompt + 1K generation at batch 8 caches the same 32,768 tokens as 32K at batch 1 — both give 20.83 GB (19.40 GiB).

## Quantization flips which term dominates

With Qwen3 8B at 4-bit weights and BF16 KV cache, the **KV cache (4.5 GiB) is larger than the weights (3.73 GiB)**. Dropping the cache to 8-bit flips it back (3.73 vs 2.25 GiB). Practical caveats: 4-bit assumes exactly 4 bits/weight and ignores scaling factors, zero points, padding, and higher-precision kept layers — and whether a weight/KV precision combination works depends on your inference library.

## MoE: count all parameters, not active ones

Qwen3 30B-A3B activates ~3B parameters per token, but the next token may route to different experts, so **all 30B must stay resident** (60 GB in BF16). Similarly Qwen4 35B-A3B carries ~20B of n-gram lookup tables that alone take 10 GB at 4 bits — offloading them to CPU/SSD frees GPU memory unless CPU and GPU share memory (e.g. DGX Spark, where keeping the table on SSD and loading rows as needed is the practical option).

## Approximations the estimate makes

- Shared prefixes counted per sequence: 8 prompts with an identical 512-token system prompt cost 8 × 512 cached tokens (prefix sharing and beam search ignored).
- Sliding-window layers: if the inference library discards old entries, a 4K-window layer needs only the last 4K tokens; without per-layer window info the full sequence is counted (e.g. Tencent Hy4-flash: all 32K in 12 global layers, last 512 in 30 sliding-window layers).
- Excluded: temporary index buffers, fixed recurrent state, optional multi-token prediction layers, activations/prefill buffers, and allocator overhead — on a 24 GB GPU with 20.83 GB used, the ~3.17 GB remainder is exactly what activations and the allocator eat.

## Why this matters for serving decisions

- KV-cache quantization (16 → 8 bit) is often the cheapest long-context win once weights are already quantized.
- Batch size trades directly against context length in the same budget.
- GQA group size is a first-order architectural lever on KV-cache size at design time.

## References

- Interactive calculator: [LLM Memory Calculator — Sebastian Raschka](https://sebastianraschka.com/llm-architecture-gallery/memory-calculator/)
- Per-layer KV-cache notes: [KV cache calculations](https://sebastianraschka.com/llm-architecture-gallery/kv-cache-calculations/)
- Background: [Coding the KV Cache in LLMs](https://magazine.sebastianraschka.com/p/coding-the-kv-cache-in-llms)
- Related KB notes in `cloud-infrastructure/llm-serving` (BraidKV, MementoKV, KVCC)
