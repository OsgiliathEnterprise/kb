---
title: Running Gemma 4 on Desktop GPUs and NPUs with LiteRT Accelerator Backends (TensorRT
  RTX, Core AI, OpenVINO)
diataxis: How-to Guide
domain: cloud-infrastructure
topic: edge-compute
source: HackerNews
source_url: https://developers.googleblog.com/run-gemma-4-faster-on-desktop-with-new-litert-accelerators/
date: 2026-12-18
keywords:
- knowledge-base
- edge-compute
- cloud-infrastructure
- how-to
---
# Running Gemma 4 on Desktop GPUs and NPUs with LiteRT Accelerator Backends

Google's LiteRT (the renamed TFLite runtime, `google-ai-edge/LiteRT-LM`) now ships three vendor-co-engineered desktop accelerator backends behind its **portable API** — no vendor-specific rewrites or manual engine builds. Use this guide to pick a backend for desktop/on-device Gemma 4 workloads and understand what each does under the hood.

## Step 1 — Pick your accelerator

| Backend | Model | Hardware | Headline result (vs LiteRT baseline/llama.cpp) |
| --- | --- | --- | --- |
| **NVIDIA TensorRT RTX** | Gemma 4 26B-A4B (MoE) | RTX 5080 (16 GB), RTX Spark laptops | 64k prefill 1.6x faster (TTFT 15.1 s → 9.0 s), decode 1.4x faster (108.2 → 159.8 tok/s); up to 256k context |
| **Apple Core AI (Neural Engine)** | Gemma 4 E2B | MacBook Pro M4 Pro | 24-page → 128-token summarization 1.5x faster with **13.2x less energy** than LiteRT's GPU backend |
| **OpenVINO** | Gemma 4 12B | Intel Core Ultra Series 3 NPU (386H) | ~1.3x faster decode at roughly half the SoC energy per token vs the iGPU via ML Drift WebGPU |

Rule of thumb: **TensorRT RTX** for long-context code generation on NVIDIA desktops; **Core AI** for battery-sensitive background tasks on Apple Silicon (leaves GPU free for UI/video); **OpenVINO NPU** for offline voice/long-context on Lunar Lake-class Intel laptops.

## Step 2 — Get pre-converted models and run

Models are pre-converted on Hugging Face under [litert-community](https://huggingface.co/litert-community):

- `litert-community/gemma-4-26B-A4B-it-litert-lm` (TensorRT RTX)
- `litert-community/gemma-4-E2B-it-litert-lm` (Core AI / ANE)

Quickstarts: [NVIDIA TensorRT RTX guide](https://developers.google.com/edge/litert/next/nvidia), [Apple NPU guide](https://developers.google.com/edge/litert/next/litert_lm_npu#apple), [Intel OpenVINO guide](https://developers.google.com/edge/litert/next/litert_lm_npu#intel). The [Antigravity SDK](https://antigravity.google/product/antigravity-sdk/) supports TensorRT RTX as an opt-in backend for coding-agent workloads ([opt-in guide](https://developers.google.com/edge/litert-lm/integrations/antigravity)).

## Step 3 — Know what the backends do under the hood

**TensorRT RTX (1.7):** JIT-compiles and caches TensorRT engines tuned to the user's GPU on first load. Weight-stripped compiled subgraphs + CUDA virtual memory let LiteRT share a single weight store across compiled models (faster compilation, smaller disk/RAM footprint). LiteRT injects its own CUDA kernels as plugins — quantized math, MoE routing, attention — alongside TensorRT RTX's native graph fusions and CUDA graphs. For MoE models whose experts weigh ~11.6 GB, KV caches stay in VRAM and overflow weights stream over **CUDA host-mapped memory with a single configuration setting** (no manual per-layer flags). 128k/256k context needs ≥20 GiB free host memory.

**Core AI:** on first load, Core AI specializes and caches the model on-device for the exact Apple silicon + OS version. Long-context prefill on the Neural Engine uses **blocked attention** (attention computed in smaller blocks) to keep large prompts fast.

**OpenVINO:** routes Gemma 4 12B to the Intel NPU on Core Ultra Series 3 through the OpenVINO toolkit, targeting offline voice rewrites and long-context workflows.

## Step 4 — Interpret the benchmarks honestly

Google's Dec-2026 numbers are warm-cache, FP16 KV, mean-of-repetitions-after-warm-up, and **run without the MTP drafter** for apples-to-apples against llama.cpp v1.1.1 (Unsloth QAT UD-Q4_K_XL, CUDA backend). TensorRT RTX uses blockwise INT4 quantization-aware training (QAT) checkpoints. Surface Laptop Ultra with RTX Spark at 32k context: prefill 3,687 tok/s (TTFT −42% vs llama.cpp), decode 72.7 tok/s. Treat vendor-published comparisons as directional; re-benchmark on your own workload before committing.

## Why on-device

Offline operation, low latency, zero per-token cloud cost, and sensitive data never leaves the machine — the same motivations as [ESPA on-device serving](../../../explanations/cloudinfrastructure/edgecompute/explanation-espa-on-device-trillion-parameter-serving.md), now with vendor-optimized NPU paths.

## References

- [Google Developers Blog: Run Gemma 4 faster on desktop with new LiteRT accelerators](https://developers.googleblog.com/run-gemma-4-faster-on-desktop-with-new-litert-accelerators/)
- [LiteRT-LM on GitHub](https://github.com/google-ai-edge/LiteRT-LM)
- [litert-community models on Hugging Face](https://huggingface.co/litert-community)
- [TensorRT RTX documentation](https://docs.nvidia.com/deeplearning/tensorrt-rtx/latest/index.html)
