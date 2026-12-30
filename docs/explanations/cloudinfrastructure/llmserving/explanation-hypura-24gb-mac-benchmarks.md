---
title: Hypura Storage-Tiered LLM Serving on a 24 GB Mac
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: DEV.to Tech News
source_url: https://dev.to/laszlo_schffer_0f42fb9aa/running-336-gb-qwen-4-gemma-4-26b-and-muse-glimmer-15-locally-on-a-24-gb-mac-mini-m4-pro-150k
date: '2026-12-29'
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# Hypura Storage-Tiered LLM Serving on a 24 GB Mac

Hypura is a public macOS inference project that claims to stream models larger than unified memory across Metal GPU, RAM, and NVMe. Its reported use case is local agent workloads with large tool prompts, not a general replacement for distributed serving.

The repository is a public fork and its README discloses that the fork's code was authored by AI coding agents while architecture, hardware benchmarking, testing, signing, and releases were directed by a human. Treat the performance numbers as author-reported until reproduced on your hardware and model files.

## Architecture claims

- Models that fit in unified memory run directly on Metal.
- Oversized MoE models stream layers across GPU, RAM, and NVMe using expert routing, neuron caching, and dense-FFN pooling.
- A disk KV prefix cache stores reusable system/tool prefixes under `~/.hypura/kv_cache/`.
- Compact sliding-window attention KV is controlled with `swa_full=false`.
- OpenAI `/v1/*` and Ollama `/api/*` compatibility is advertised, but compatibility should be tested for streaming, tool calling, and modality behavior.

The benchmark document reports that increasing Qwen 4 prefill `ubatch` from 1024 to 2048 reduced one cold-prefill run from 633.9 s to 312.7 s while adding about 1 GiB to the Metal compute buffer. It also reports warm Disk KV restores of roughly 0.1–0.7 s. These are specific measurements, not portable performance guarantees. The DEV.to article refers to v0.3.8 while the linked benchmark document identifies v0.3.6; restore timings also vary by run, so the range is approximate rather than a uniform measurement.

## Evaluate before adopting

```bash
python3 scripts/bench_live_compare.py \
  --url http://127.0.0.1:6000 \
  --models qwen4-35b-a3b-q4_k_m lklimek/gemma4-text:26b-a4b-it-qat muse-glimmer-1.5-latest \
  --tools 22 --max-tokens 512 \
  --markdown-out docs/bench_latest.md
```

Compare cold and warm latency, generation speed, SSD reads/writes, memory headroom, and tool-call correctness. Benchmark your own prompt and held-out tests; do not infer quality from tokens per second alone. The repository also disables speculative decoding for A/B testing with `HYPURA_DISABLE_SPECULATIVE=1`.

## References

- [DEV.to article](https://dev.to/laszlo_schffer_0f42fb9aa/running-336-gb-qwen-4-gemma-4-26b-and-muse-glimmer-15-locally-on-a-24-gb-mac-mini-m4-pro-150k)
- [Hypura repository, disclosure, and benchmarks](https://github.com/lschaffer/hypura)
- [Live 24 GB benchmark details and runner](https://github.com/lschaffer/hypura/blob/main/docs/LIVE_BENCHMARK_24GB_M4_PRO.md)
