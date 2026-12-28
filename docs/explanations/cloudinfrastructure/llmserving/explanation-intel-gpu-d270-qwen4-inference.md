---
title: 'Intel GPU D270: Qwen4 inference optimizations and benchmark interpretation'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: HackerNews
source_url: https://www.intel.com/content/www/us/en/newsroom/news/artificial-intelligence/gpu-d270-frontier-ai-models.html
date: 2026-12-28
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# Intel GPU D270: Qwen4 inference optimizations and benchmark interpretation

## Why this matters

Intel's announcement is not only a hardware specification. It describes how quantized weights and KV cache, fused kernels, XPU graphs, and multi-token prediction (MTP) speculative decoding interact in SGLang and vLLM. The reported numbers are early Intel measurements on pre-production hardware, not portable benchmark results.

## Architecture and optimizations

- Intel describes the D270 as Xe3P with up to 480 GB of LPDDR5X memory, a 350 W power envelope, PCIe form factor, and air-cooled deployment.
- Qwen4-35B-A3B runs its MoE layers as MXFP4 W4A4 GEMMs. The KV cache is also MXFP4, with FP8 keys for the sparse-attention indexer. Intel says this layout can hold about three times as many tokens as BF16.
- Decode uses a fused MoE kernel for routed and shared experts, linear and sparse attention, hyper-connections, and a 256-expert mixture. Small router and attention operations are fused into a small set of kernels; full XPU graphs avoid host synchronization and recompilation.
- The native MTP head supplies draft tokens. SGLang adds a dedicated linear-attention verification kernel, row-split sampling kernels, and GPU-side state commits. vLLM restricts sampling and verification to tokens that can actually be selected. Prefix caching checkpoints recurrent state so speculative decoding can continue across those layers.

## Reported benchmark

- Workload: Qwen4-35B-A3B, MXFP4, 8,192 input tokens and 1,024 output tokens, AIPerf neutral text, MTP enabled, one D270, with both SGLang and vLLM on XPU.
- Interactive inference: nearly 1,000 output tokens/s aggregate output throughput with mean time per output token (TPOT) below 8 ms.
- High-throughput serving: over 2,000 output tokens/s aggregate output throughput with mean TPOT below 30 ms.
- Reported MTP acceptance: SGLang acceptance length 2.82 and acceptance rate about 60.5%; vLLM acceptance length 2.60 and rate about 53.3%.
- The chart describes the horizontal axis as the 90th-percentile output tokens/s per user. Do not confuse that per-user metric with the aggregate throughput figures in the headline.
- Serving configuration: concurrency 1/8/16/32/64, 16,384 batched tokens, 1,024 maximum sequences, block size 64, prefix caching on, asynchronous scheduling, GPU memory utilization 0.9, and a fresh server per shape.
- Client configuration: AIPerf 0.14.0 chat streaming, `ignore_eos`, seed 42, warm-up requests equal to concurrency, and the median of three iterations. Power was sampled every 100 ms.
- The benchmark used one pre-production TP1 card out of four installed, with 160 GiB LPDDR5X per card and a 350 W power cap. This is not the same configuration as the maximum 480 GB specification.

## Operational interpretation

When evaluating D270, record the model checkpoint and quantization, KV-cache precision, framework and kernel commits, MTP settings, input/output lengths, concurrency, batch and block sizes, prefix-caching state, and whether a metric is aggregate or per-user p90. Do not compare these figures directly with CUDA or Apple Silicon results without matching those conditions.

[Excalidraw diagram: D270 model, cache, kernel, serving, and MTP flow](explanation-intel-gpu-d270-qwen4-inference.svg)

## Related notes

- [Multi-token prediction drafting](explanation-multi-token-prediction-drafting.md)
- [DeepSeek-V4.1-Flash on one GB10](../../../how-to/cloudinfrastructure/llmserving/howto-deepseek-v41-flash-single-gb10.md)

## References

- [Intel GPU D270 announcement, optimization details, and benchmark configuration](https://www.intel.com/content/www/us/en/newsroom/news/artificial-intelligence/gpu-d270-frontier-ai-models.html)
