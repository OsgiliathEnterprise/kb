---
title: 'GB300 Speed on B200 Hardware: Maxwell''s Single-Engine, End-to-End-Latency-Optimized
  DeepSeek-V4.1-Flash Serving on AgentX'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: HackerNews
source_url: https://www.doubleai.com/research/gb300-speed-on-b200-hardware
date: '2026-12-07'
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# GB300 Speed on B200 Hardware: Maxwell's Single-Engine, End-to-End-Latency-Optimized DeepSeek-V4.1-Flash Serving on AgentX

DoubleAI reports that **Maxwell** — their "code execution model" that rewrites kernels/pipelines end-to-end — produced the fastest known end-to-end serving of **DeepSeek-V4.1-Flash on NVIDIA B200s**, beating every published comparable **GB300** setup on InferenceX. The headline numbers (as claimed by the vendor, measured on the AgentX benchmark):

| Metric | Claim |
| --- | --- |
| Peak throughput | **3× vLLM's peak** on B200 |
| Per-user speed at >100 concurrent sessions | **2× vLLM** end-to-end, while GPUs still produce more tokens total |
| Low-load p90 end-to-end speed vs best published B200 setup | **+31%** @ 1 session, **+32%** @ 8, **+28%** @ 16 |
| Concurrency headroom | **4× more agents** than any published B200 run; 1,024 sessions on a single node → ~5,000 tok/s/GPU while streaming ~40 tok/s per agent |
| Roofline proximity | within **~10%** of memory-bandwidth/compute roofline from 64–256 sessions; essentially at it at 64 |
| Time-to-first-token | p90 **~0.2 s** across 1–128 concurrent sessions (several× better than vLLM/SGLang at 128) |
| Single-agent speed | ~30% faster than the best published setup |

## Why the metric choice matters more than the numbers

The methodological point worth stealing: for **agentic workloads**, decode speed is the wrong metric. Agent turns are multi-turn (model → tool calls → back into model), most wall-clock time is spent waiting on the model, and **every turn pays the prefill wait** — under load, time-to-first-token can be *half the turn*. So Maxwell was optimized for **end-to-end latency** (request → last token, TTFT included), and measured with **AgentX**: SemiAnalysis's benchmark that **replays real Claude Code sessions** (subagents and tool-pause timing included) against an inference server, reporting both throughput/GPU and per-user end-to-end speed. AgentX 1.0 is the first fully open-source multi-turn agentic coding benchmark at 1M context, hosted on InferenceX.

Two secondary findings that expose benchmark hygiene issues:

- **vLLM/SGLang "lines" are not engines, they're per-load tuned configs.** Published AgentX points each come from a separate launch tuned for that exact concurrency. Maxwell claims a **single engine configuration that adapts while serving** — switching topology, hot-swapping kernels, and changing scheduling policy as load moves from 1 to 1,024 sessions.
- **Published baselines stop at 128/256 sessions because vLLM crashes at ≥512.** High-concurrency stability is itself the differentiator being claimed.

## What the public InferenceX baseline actually contains

Before accepting Maxwell's "beats every published comparable" framing, know what it is beating: as of the latest public runs (2026-11-05 → 2026-11-09), InferenceX had **22 benchmarked configs** for DeepSeek-V4.1-Flash on B200, all from **SGLang and vLLM in FP4**, measured on the AgentX agentic-coding workload via public, reproducible GitHub Actions runs. The measured frontier reached ~326k tokens/s/GPU at a 150 tok/s per-user target and ~211k at 200 tok/s (best engine: vLLM FP4). Two implications: (1) the baselines Maxwell compares against are FP4 static configs, not a tuned-every-load engine; (2) InferenceX data is mirrored on unofficial replicas that warn their numbers "may be modified or out of date" — cite the official run page, not a mirror screenshot.

## Caveats before quoting these numbers

- **Vendor research marketing**, published Nov 11, 2026; methodology posts (correctness checking — how a "speedup" that is actually a bug gets caught, and cross-model/hardware generalization) are promised but not yet out.
- The **GB300 comparison is fairness-bounded**: only GB300 runs on ≤4 GPUs (one NVL72 tray) are compared, since >4-GPU runs use prefill–decode disaggregation, a different serving mode. Per-GPU counts divide by **all** GPUs (prefill + decode); InferenceX's site divides disaggregated runs by decode GPUs only, which would show those runs 1.4–2.5× higher.
- Roofline estimates are theirs, factoring in agent tool-wait time.
- Maxwell-optimized models are slated for OpenRouter — treat as pre-peer-review.

## Operational takeaways

1. For agent fleets, **measure p90 end-to-end per user including TTFT**, not tokens/s decode alone; a tool like AgentX-style trace replay (real sessions, real pauses) catches regime collapses that fixed-sequence benchmarks miss.
2. Test baselines at **concurrency beyond your expected load** — published vLLM/SGLang configs breaking at 512 sessions means mid-scale agent traffic may need topology/kernel/schedule adaptation that static configs don't provide.
3. When reading InferenceX comparisons, **check the per-GPU denominator convention** (all-GPU vs decode-only) before believing disaggregation wins.
4. AI-driven whole-stack serving optimization (kernel rewrite + scheduler + topology, verified against output-equivalence) is now a credible path to multi-fold gains on existing silicon — cheaper than a GPU SKU upgrade, but demand the correctness methodology before production.

## References

- DoubleAI research post (primary source): [https://www.doubleai.com/research/gb300-speed-on-b200-hardware](https://www.doubleai.com/research/gb300-speed-on-b200-hardware)
- SemiAnalysis InferenceX / AgentX agentic benchmarks: [https://inferencex.semianalysis.com/agentx](https://inferencex.semianalysis.com/agentx)
- InferenceX public baseline run page, DeepSeek V4.1 Flash on B200 (22 configs, SGLang/vLLM FP4): [https://inferencex.semianalysis.com/run/deepseek-v41-flash-on-b200](https://inferencex.semianalysis.com/run/deepseek-v41-flash-on-b200)
- AgentX metrics & methodology (open benchmark, privacy-preserving trace shapes): [https://semianalysis.com](https://semianalysis.com)
- vLLM project: [https://github.com/vllm-project/vllm](https://github.com/vllm-project/vllm)
- SGLang project: [https://github.com/sgl-project/sglang](https://github.com/sgl-project/sglang)
- DeepSeek-V4.1-Flash model card: [https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash)
