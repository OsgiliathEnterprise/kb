---
title: Run DeepSeek-V4.1-Flash-1214 on One GB10 with SSD Expert Offloading
diataxis: How-to Guide
domain: cloud-infrastructure
topic: llm-serving
source: HackerNews
source_url: https://runtimenotes.com/blog/optimizing-deepseek-v4-1-flash-1214-inference-on-a-single-gb10/
date: 2026-12-28
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- how-to
---
# Run DeepSeek-V4.1-Flash-1214 on One GB10

The source describes a fork of `spark-engine` that runs the approximately 510 GB DeepSeek-V4.1-Flash-1214 model on one GB10 with 128 GB of unified memory. It combines 2-bit routed-expert weights, DSpark speculative decoding, batched SSD reads, and computation overlapped with storage I/O. The throughput and accuracy figures below are author-reported, not independently reproduced.

## Why SSD offloading is viable

The model has 40 layers and uses top-6 routing across 384 experts per layer. Only a subset of experts is needed for a token, so most weights can remain on SSD while the rest stay in unified memory. The source measures roughly 225 GB/s for unified memory versus 12 GB/s for SSD; shared weights take about 38 ms per pass, while expert loads account for most of the remaining wait.

The largest single gain came from 2-bit experts: SSD wait fell from about 170 ms to 30 ms and the mixed-prompt throughput rose from 12.4 to 30.3 tok/s. Later batching, prefetching, and overlap work brought the 12-prompt mix to 37.3 tok/s, with about 50 tok/s on code and 27 tok/s on prose in the first article.

![GB10 inference path with resident weights and SSD-backed experts](howto-deepseek-v41-flash-single-gb10.svg)

## Setup recipe from the companion post

Requirements reported by the author: GB10 with CUDA 13.0 and Python 3.12, about 360 GB of free disk, and an SSD reading at about 10 GB/s.

```bash
git clone https://github.com/runtimenoteslabs/DeepSeek-V4.1-Flash-1214-1x-DGX-Spark
cd DeepSeek-V4.1-Flash-1214-1x-DGX-Spark/one-box
./1-build.sh
./2-download.sh converted
sudo ./ssd-latency.sh on
./serve.sh start
./test.sh ask
./test.sh mix_bench
./serve.sh stop
```

The server exposes an OpenAI-compatible API on `127.0.0.1:8888/v1`. It has no password and is localhost-only; do not expose it directly without adding authentication and network controls. The companion recipe also documents `CONTEXT`, `USERS`, `DS41_PCACHE`, and `GUARD_MIB` settings.

## Accuracy and limits

The 2-bit weights cost about three to four points on hard multiple-choice questions in the author's tests. On 3,114 comparison tasks, the largest reported drops were on MMLU-Pro and German MMMLU; math, coding, and tool-call results were closer. The author lists untested cases including more than four users, prompts above 120,000 tokens, highest thinking effort, and long agentic coding jobs.

This is a useful complement to the existing Axel Labs RTX 4090/CPU-offload benchmark, but it uses a different engine, hardware, precision, and workload.

## References

- [Original engineering walkthrough](https://runtimenotes.com/blog/optimizing-deepseek-v4-1-flash-1214-inference-on-a-single-gb10/)
- [Benchmarks and setup recipe](https://runtimenotes.com/blog/deepseek-v4-1-flash-1214-on-one-gb10-benchmarks-and-recipe/)
- [Single-box engine repository](https://github.com/runtimenoteslabs/DeepSeek-V4.1-Flash-1214-1x-DGX-Spark)
- [Related Axel Labs single-GPU benchmark](../../../explanations/cloudinfrastructure/llmserving/explanation-deepseek-v41-flash-single-gpu-cpu-offload-benchmark.md)
