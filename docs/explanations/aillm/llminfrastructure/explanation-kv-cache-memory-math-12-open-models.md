---
title: 'KV Cache Memory Math: One Formula, 12 Open Models at 32K, 128K and 1M Context'
diataxis: Explanation
domain: AI-LLM
topic: LLM-Infrastructure
source: DEV.to Tech News
source_url: https://dev.to/huang_stephen/kv-cache-memory-math-one-formula-12-open-models-at-32k-128k-and-1m-4ekg
date: 2026-12-15
keywords:
- knowledge-base
- LLM-Infrastructure
- AI-LLM
- explanations
---
# KV Cache Memory Math: One Formula, 12 Open Models at 32K, 128K and 1M Context

Qwen2.5-7B-Instruct-1M's weight files total just over 15 GB, yet its official README asks for **at least 120 GB of GPU memory** to process a 1M context. The gap is mostly KV cache: every layer keeps one Key and one Value vector per token for the life of the request, so the cache grows linearly with context length and per concurrent request. The headline lesson from a 12-model comparison: **parameter count is basically useless for guessing KV size** — DeepSeek-V3 (671B params) needs ~8.6 GiB of KV at 128K, roughly *half* of Llama-3.1-8B (16 GiB). What matters is the attention architecture in `config.json`.

![Same 128K context, 46x spread: GLM-4.6 46 GiB down to Kimi-Linear 1.0 GiB](kv-cache-12-models-128k.svg)

## The one-line formula

```
KV memory = 2 × layers × KV_heads × head_dim × seq_len × bytes_per_element × concurrent_requests
```

Every model-specific input comes from the model's Hugging Face `config.json`:

| Term | Config field | Notes |
|---|---|---|
| 2 | — | one K and one V per token |
| Layers | `num_hidden_layers` | hybrid architectures: count each layer type separately |
| KV heads | `num_key_value_heads` | **not** `num_attention_heads` — GQA makes this 4x–16x smaller |
| head_dim | `head_dim` | if missing, `hidden_size ÷ num_attention_heads` |
| Seq length | you decide | prompt **plus** generated output |
| Bytes/element | KV storage precision | 2 for BF16, 1 for FP8 |
| Concurrent requests | you decide | each request keeps its own KV; weights are shared |

Worked example, Llama-3.1-8B (32 layers, 8 KV heads, head_dim 128, BF16): 2 × 32 × 8 × 128 × 2 = 131,072 B = **128 KiB per token**, so a 131,072-token (128K) context needs exactly **16 GiB** — slightly more than the ~15 GiB of weights. There is no "Q cache": a past token's Query is consumed in its own step and never needed again.

## Sizing concurrency on a GPU (vLLM arithmetic)

An H100 "80 GB" shows 81,559 MiB in `nvidia-smi` (~79.6 GiB); vLLM's default `gpu-memory-utilization = 0.92` leaves ~73.3 GiB for inference. Subtract 15 GiB of weights → ~58.3 GiB for KV:

- at 32K per request (4 GiB each) → ~**14 concurrent requests**
- at 128K per request (16 GiB each) → only ~**3**

Activations and framework overhead shave this further. Context length and concurrency compete for the same memory; do this arithmetic before launch instead of reading OOM errors after (same method as Baseten's inference guide).

## 12 open models at 32K / 128K / 1M (BF16, single request, GiB)

| Model | Cache structure | Per token | 32K | 128K | 1M |
|---|---|---|---|---|---|
| GLM-4.6 | 92 L × 8 × 128 | 368 KiB | 11.5 | 46.0 | 351.0* |
| Llama-3.1-70B | 80 L × 8 × 128 | 320 KiB | 10.0 | 40.0 | 305.2* |
| Qwen3-32B | 64 L × 8 × 128 | 256 KiB | 8.0 | 32.0* | 244.1* |
| MiniMax-M2 | 62 L × 8 × 128 | 248 KiB | 7.8 | 31.0 | 236.5* |
| Qwen3-235B-A22B | 94 L × 4 × 128 | 188 KiB | 5.9 | 23.5 | 179.3* |
| Llama-3.1-8B | 32 L × 8 × 128 | 128 KiB | 4.0 | 16.0 | 122.1* |
| Gemma 3 27B | 10 global L × 16 × 128 + 52 sliding-window | 80 KiB + 416 MiB fixed | 2.9 | 10.4 | 76.7* |
| DeepSeek-V3 | 61 MLA L × (512+64) | 68.6 KiB | 2.1 | 8.6 | 65.4* |
| Qwen2.5-7B-Instruct-1M | 28 L × 4 × 128 | 56 KiB | 1.8 | 7.0 | 53.4 |
| gpt-oss-120b | 18 global L × 8 × 64 + 18 sliding-window | 36 KiB + 4.5 MiB fixed | 1.1 | 4.5 | 34.3* |
| Qwen3-Next-80B-A3B | 12 full-attn L × 2 × 256 + 36 linear | 24 KiB + ~36 MiB fixed | 0.8 | 3.0 | 22.9* |
| Kimi-Linear-48B | 7 MLA L × (512+64) + 20 linear | 7.9 KiB + ~20 MiB fixed | 0.3 | 1.0 | 7.5 |

\* exceeds the model's configured max length — extrapolated from the formula, not supported. At the same 128K context the largest entry is **46× the smallest**, and the spread has no correlation with parameter count.

## Three architectures that break the plain formula

1. **MLA (Multi-head Latent Attention)** — DeepSeek-V3, Kimi-Linear's full-attention layers: each layer stores one compressed 512-dim vector per token plus 64 dims of positional info. No factor of 2, no head count — just `(512 + 64) × bytes × layers`.
2. **Sliding window** — Gemma 3 (window 1,024) and gpt-oss (window 128) keep only recent tokens in their sliding layers, so past the window that portion stops growing and becomes a **fixed cost**.
3. **Linear attention** — Qwen3-Next and Kimi-Linear's linear layers hold a fixed-size state matrix regardless of length (double it if your framework stores that state in FP32 rather than BF16).

These hybrid designs are why Kimi-Linear-48B costs 1.0 GiB at 128K while Llama-3.1-8B costs 16 GiB — long-context serving economics are driven by attention structure, not model scale. Related levers: KV quantization to FP8/q8_0/q4_0 (see [[explanation-vram-budget-kv-cache-sizing-formulas]]) and prefix reuse ([[explanation-prefixbench-h100-prefix-reuse-ttft]]).

## References

- Original article: [KV Cache Memory Math: One Formula, 12 Open Models at 32K, 128K and 1M — DEV.to](https://dev.to/huang_stephen/kv-cache-memory-math-one-formula-12-open-models-at-32k-128k-and-1m-4ekg)
- Companion note (local/Ollama VRAM budgeting): [[explanation-vram-budget-kv-cache-sizing-formulas]]
- Further reading: [vLLM configuration: gpu_memory_utilization](https://docs.vllm.ai/en/stable/configuration/optimization.html), [DeepSeek-V3 MLA section](https://arxiv.org/abs/2412.19437)
- Related: [[explanation-tpu-sync-kv-cache-transfer]], [[explanation-fairinference-token-latency-fairness-llm-serving]]
