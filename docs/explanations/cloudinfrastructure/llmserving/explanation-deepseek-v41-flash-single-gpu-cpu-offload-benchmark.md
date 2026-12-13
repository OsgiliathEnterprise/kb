---
title: 'Unmodified 748B DeepSeek-V4.1-Flash on One RTX 4090: CPU-Offloaded Inference
  Benchmarks (Axel Labs)'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: HackerNews
source_url: https://axel-labs.com/research/deepseek-v4-1-flash-on-one-rtx-4090
date: 2026-12-04
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# Unmodified 748B DeepSeek-V4.1-Flash on One RTX 4090: CPU-Offloaded Inference Benchmarks (Axel Labs)

Axel Labs ran the **full 748-billion-parameter DeepSeek-V4.1-Flash** model (checkpoint `deepseek-ai/DeepSeek-V4.1-Flash-1017`, released October 17, 2026, MIT license, official FP8 + MXFP4 weights) on a single machine with **one active 24 GB RTX 4090** and one AMD EPYC 9534 CPU socket. The official release is 510.3 GB, so host memory dominates: the Axel Engine used **468.1 GiB of resident host RAM** while serving the weights at their release precision, with **0 B of swap**.

![748B DeepSeek-V4.1-Flash on one RTX 4090](explanation-deepseek-v41-flash-single-gpu-cpu-offload-benchmark.svg)

## Headline numbers (the "pelican" run)

Workload: generate an animated SVG of a pelican riding a bicycle with an RTX 4090 strapped to its back. Thinking mode off; the model stopped naturally after the closing `</svg>` tag.

| Metric | Value |
|---|---|
| Output | 6,862 committed tokens in 91.61 s |
| Time to first token (TTFT) | 4.50 s |
| Decode throughput | 78.76 tok/s |
| End-to-end throughput | 74.91 tok/s |
| VRAM used | 22.7 of 24.0 GiB (other three installed GPUs idle at 1 MiB) |
| Host memory | 468.1 GiB resident, 0 B swap |

How the throughput figures are computed: the client received one token in the first delivery; the remaining 6,861 arrived over 87.1076 s, giving the 78.76 tok/s decode rate. The end-to-end figure counts all 6,862 tokens over the full 91.6069 s from request to completion.

**Workload matters:** in a separate benchmark on the same machine, 18 shorter prose and coding requests (each with a 256-token output limit) averaged only **42.81 committed decode tok/s** in aggregate. The SVG run is faster because long single-stream generations keep the offload pipeline saturated; short mixed workloads do not.

## Long-context retrieval test

A second test on the same hardware: a synthetic engineering log of **127,993 tokens**, asking for three specific values (a calibration checksum near the beginning, a thermal interlock token near the middle, a verification sign-off key near the end) as JSON.

With thinking enabled, DeepSeek returned all three values exactly, each under the correct JSON key — but the first token arrived after **196.90 s**. The run produced 183 output tokens across reasoning and final JSON, averaging 59.69 tok/s over the remaining 3.05 s of decode; the complete request took **199.95 s**.

## Why this result is interesting

- **A single consumer GPU + one server CPU can serve a full 748B checkpoint interactively** — at the cost of ~468 GiB of host RAM and a prefill penalty that scales with context (4.5 s TTFT for short prompts vs ~197 s for a 128K-token prompt).
- **No re-quantization:** the run used the official FP8 + MXFP4 weights at release precision, all 52 manifest files verified by SHA-256 — so the numbers transfer directly to the published checkpoint.
- **Verifiable evidence:** a proof packet ships with the post (exact prompt, byte-for-byte SVG response, receipt JSON with hardware/token/timing data, and SHA-256 checksums for all three), plus original-speed video recordings of both runs.
- **Economics question posed by the authors:** what would it cost to own such a machine? They plan to repeat the same workloads on lower-cost DDR4 systems to measure how much of the model must stay in fast memory, and what that does to TTFT and decode speed.

## Practical reading for LLM serving

- CPU-offloaded inference is viable for **latency-tolerant, single-stream** workloads (agents doing occasional long generations), not for high-concurrency serving — compare with [[explanation-qwen-lambda-fanout-cpu-inference]] and the KV-cache offloading notes in this topic.
- TTFT under long context is the dominant cost driver when weights live in host RAM; expect roughly two orders of magnitude difference between a short prompt and a 128K-token prefill on the same hardware.
- Benchmark claims about "X tok/s" must always be read alongside the workload shape: one saturated long generation vs an aggregate of short requests can differ by ~45% on identical hardware.

## Related

- [[explanation-qwen-lambda-fanout-cpu-inference]] — CPU inference with fan-out for Qwen models.
- [[reference-moe-core-expert-offloading-residency]] — MoE expert offloading and residency strategies.
- [[howto-retry-llm-api-calls-backoff-jitter-fallback]] — client-side resilience around slow first tokens.

## References

- [Unmodified 748B DeepSeek-V4.1-Flash on one RTX 4090 — Axel Labs](https://axel-labs.com/research/deepseek-v4-1-flash-on-one-rtx-4090)
- [Pelican run proof packet (ZIP: prompt, SVG, receipt, checksums)](https://axel-labs.com/research/deepseek-v4-1-flash-on-one-rtx-4090/axel-engine-pelican-proof.zip)
- [DeepSeek-V4.1-Flash-1017 release coverage — MarkTechPost](https://www.marktechpost.com/2026/10/17/deepseek-just-released-v4-1-flash-1017-scores-77-0-on-deepswe-opens-search-api/)
- [DeepSeek-V4.1-Flash GGUF builds (748B params) — Hugging Face](https://huggingface.co/mxxm-t/DeepSeek-V4.1-Flash-GGUF)
