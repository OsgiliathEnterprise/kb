---
title: 'Worked Example: LLM Inference Memory Math and Serving Decisions — Weights
  and GQA KV Cache'
diataxis: Example
domain: ai-machine-learning
topic: resource-optimization
source: Sebastian Raschka (LLM Architecture Gallery)
source_url: https://sebastianraschka.com/llm-architecture-gallery/memory-calculator/
date: 2026-12-23
keywords:
- knowledge-base
- resource-optimization
- ai-machine-learning
- examples
---
# Worked Example: LLM Inference Memory Math — Weights and GQA KV Cache for Qwen3 8B

## The Two Formulas

```text
Weight bytes     = parameter count × weight bits ÷ 8
KV-cache bytes   = cached elements per token × context tokens × batch size × cache bits ÷ 8
```

Both multiply element count by bits-per-element, then divide by 8 to get bytes. GB vs GiB matters when comparing to spec sheets: 1 GB = 10⁹ bytes, 1 GiB = 2³⁰ bytes — 16 billion bytes ≈ 14.90 GiB.

## Example 1: Qwen3 8B Weights in BF16

```text
8,000,000,000 params × 16 bits ÷ 8 = 16.00 GB  (≈ 14.90 GiB)
```

## Example 2: KV Cache for One 32K Sequence (The GQA Trick)

Qwen3 8B has **32 query heads but 8 KV heads** — with grouped-query attention (GQA), heads 1–4 share one key/value pair set, heads 5–8 another, so 32 ÷ 4 = 8 KV heads. Each cached tensor has shape `(1, 8, 32768, 128)`.

```text
Per token, per tensor:  8 KV heads × 128 head-dim      = 1,024 entries
Both K and V, all layers: 36 blocks × 2 × 1,024        = 73,728 cached elements/token
In BF16: 73,728 × 2 bytes = 147,456 bytes ≈ 144 KiB per token

32K sequence, batch 1, BF16:
73,728 × 32,768 × 1 × 16 ÷ 8 = 4,831,838,208 bytes ≈ 4.5 GiB
Batch of 8: 36 GiB.
Total BF16: 14.90 GiB weights + 4.5 GiB KV = 19.40 GiB
```

Sanity check that falls out of the formulas: 4K tokens at batch 8 and 32K tokens at batch 1 cost the same KV cache (both cache 32,768 tokens).

## Example 3: When Quantized Weights Make the KV Cache the Bigger Half

Keep weights at 4-bit, keep KV at BF16: weights ≈ 3.73 GiB but KV cache stays 4.5 GiB — **the KV cache is larger than the model**. Switch KV to 8-bit too: 4.5 ÷ 2 = 2.25 GiB, weights win again. Whether the 4-bit-weights + 8-bit-KV combo is usable depends on model and inference library. Caveats: 4-bit assumes exactly 4 bits/weight and ignores scale factors, zero points, padding, and any higher-precision kept weights.

## Example 4: MoE Accounting

For Qwen3 30B-A3B, each token activates only ~3B parameters — but the next token may route to different experts, so **all 30B parameters must stay resident** (60 GB in BF16). Activated ≠ resident.

## Serving decisions and estimate limits

Merged from the public LLM-serving explanation on 2026-12-23. The same arithmetic supports several serving decisions:

- **KV-cache quantization** (16 → 8 bit) is often the cheapest long-context win once weights are already quantized.
- **Batch size** trades directly against context length in the same memory budget. A 4K prompt + 1K generation at batch 8 caches the same 32,768 tokens as 32K at batch 1; both give about 20.83 GB total in the Qwen3 8B BF16 example.
- **GQA group size** is a first-order architectural lever on KV-cache size at design time.
- For MoE models, count all resident parameters rather than only activated parameters. For example, Qwen4 35B-A3B activates about 20B parameters per token, but all 35B parameters must remain resident; its approximately 20B n-gram lookup tables alone take about 10 GB at 4 bits.

The estimate excludes temporary index buffers, fixed recurrent state, optional multi-token prediction layers, activations/prefill buffers, and allocator overhead. On a 24 GB GPU with 20.83 GB used, the roughly 3.17 GB remainder is what those runtime components and the allocator must absorb; keep an additional safety reserve for peak memory.

## Practical Rules of Thumb

- Batch 1, 4K context, Qwen3 8B BF16: ≈ 17.21 GB (16.00 weights + 1.21 KV).
- KV cache scales linearly in (context × batch) — halving either halves it.
- 8-bit KV cache halves the KV term without touching weights.
- For GPU fit checks, keep a reserve (e.g. 10% of 24 GB → 21.6 GB usable) for activations, quantization metadata, and runtime buffers; estimates exclude runtime overhead.
- Sliding-window layers only need the last window-size tokens cached if the library discards older entries (e.g. Tencent Hy4-flash: count all 32K in 12 global layers, last 512 only in 30 sliding-window layers).
- Shared prefix caveat: an identical 512-token system prompt across 8 batch sequences is counted 8 times unless prefix sharing is implemented.
- n-gram/lookup tables (where supported) can be offloaded to CPU RAM or disk — frees the equivalent in weight estimate — but on unified-memory boxes (CPU+GPU shared) this frees nothing; on a DGX Spark, keeping the table on SSD and loading rows on demand worked.

## Related Notes

- [Low GPU Utilization in LLM Inference](../../../explanations/aimachinelearning/resourceoptimization/explanation-low-gpu-utilization-in-llm-inference.md)
- [NARIQ Trellis PTQ Low-Bit GGUF](../../../explanations/aimachinelearning/resourceoptimization/explanation-nariq-trellis-ptq-low-bit-gguf.md)
- [BraidKV: Bandwidth-Demand-Aware KV Cache Placement](../../../explanations/cloudinfrastructure/llmserving/explanation-braidkv-bandwidth-demand-aware-kv-cache-placement.md)
- [MementoKV: Query-Agnostic KV Cache Compression](../../../explanations/cloudinfrastructure/llmserving/explanation-memento-query-agnostic-kv-cache-compression.md)
- [KVCC: Compiling KV Cache Optimizations](../../../how-to/cloudinfrastructure/llmserving/howto-kvcc-compiling-kv-cache-optimizations.md)

## References

- Interactive calculator: [LLM Memory Calculator — Sebastian Raschka](https://sebastianraschka.com/llm-architecture-gallery/memory-calculator/)
- Per-layer KV math: [KV-cache calculation notes](https://sebastianraschka.com/llm-architecture-gallery/kv-cache-calculations/)
- Original KV cache implementation article: [Coding the KV Cache in LLMs](https://magazine.sebastianraschka.com/p/coding-the-kv-cache-in-llms)
- Qwen3 8B config (head counts): [Qwen3-8B config.json on Hugging Face](https://huggingface.co/Qwen/Qwen3-8B/blob/main/config.json)
