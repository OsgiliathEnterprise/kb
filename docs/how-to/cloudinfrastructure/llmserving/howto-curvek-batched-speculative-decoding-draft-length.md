---
title: 'CurveK: Throughput-Curve Estimation for Batched Speculative Decoding'
diataxis: How-to Guide
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: CurveK: Throughput-Curve Estimation for Batched Speculative Decoding
  (arXiv:2612.05252)'
source_url: https://arxiv.org/abs/2612.05252
date: 2026-12-06
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- how-to
---
# CurveK: Throughput-Curve Estimation for Batched Speculative Decoding

## Overview
Speculative decoding speed depends critically on the draft length *k*, and in batched serving one shared *k* must serve requests with very different token-acceptance patterns. CurveK reframes dynamic draft-length selection as *estimating the batch throughput curve over candidate k values and picking its peak*, using data the verifier already emits.

## Problem Statement
Existing adaptive-*k* methods use arm-level rewards, draft-side statistics, or aggregate acceptance estimates. The paper shows these signals are theoretically too coarse: they don't capture how acceptance varies *across draft positions* in the current batch, which is exactly what determines throughput at each candidate *k*.

## How-to: implement position-aware draft-length selection
1. **Instrument the verifier** to record, for each request in the batch, the depth of the last accepted token (this is already available from standard speculative verification — no verification changes needed).
2. **Build the throughput curve**: from the distribution of accepted-token depths across the batch, estimate expected tokens-per-step for each candidate draft length *k*.
3. **Pick the peak** of the estimated curve as the batch's draft length for the next decoding step.
4. **No training, no extra passes** — CurveK is a lightweight estimator layer in the serving loop (evaluated inside vLLM).

## Results
- Throughput improvements over adaptive-*k* baselines with 8B and 70B models in vLLM, across diverse and mixed workloads.
- Ablations validate each design component; the curve estimates consistently select high-throughput draft lengths.

## Verified against the official record (2026-12-06)
Cross-checked against the arXiv listing (submitted 2026-12-03, 43 pages, cs.CL, Guanghui Wang et al., 11 authors) and the official Apache-2.0 implementation `Alibaba-VELLDEPTH/CurveK` (initial release 2026-12-03):

- **Objective**: at each decoding step pick batch-level *k* ∈ &#123;0, 1, …, K&#125; maximizing the estimated throughput curve
  `R(k) = (1 + mean_i min(k, Z_i)) / (1 + k · c_r)`
  where `Z_i` is a per-request EWMA estimate of accepted draft depth and `c_r = c_d/c_t` is the drafter-to-target single-forward cost ratio.
- **Estimator input**: verifier feedback vLLM already returns per request; a **+1 right-censoring correction** is applied whenever a request accepts all *k* &lt; *K* proposed tokens (otherwise depths saturate and the curve is biased low). EWMA smoothing is exposed as `VLLM_CURVEK_ALPHA` (default 0.5).
- **k = 0 is a first-class outcome**: speculation is disabled for that step (vanilla decoding with periodic probing) — the estimator can decide drafting is not worth it for the current batch mix.
- **Practical defaults**: for EAGLE-3 drafters on 8B/70B targets, `c_r ≈ 0.08` is a strong default; `scripts/measure_cr.py` profiles it per target–drafter pair. Controller rounding via `VLLM_CURVEK_ROUNDING=floor`.
- **Integration surface**: drop-in overlay for `vllm==0.11.0` (V1 engine) — `v1/spec_decode/curvek_controller.py` plus scheduler/eagle/ngram/gpu_model_runner patches; enabled by `VLLM_CURVEK_ENABLE=1`. CPU unit tests for the controller run without a GPU.
- **Contrast with stock vLLM "Dynamic Speculative Decoding"**: upstream's feature selects *k* from an **offline-profiled** lookup table (`[start_bs, end_bs, optimal_K]` per concurrency bucket). CurveK needs no offline profiling sweep — it estimates the curve **online** from verifier feedback, which is what lets it adapt to heterogeneous batch composition, not just concurrency level.

## Relevance to Our Domain
Directly applicable to any vLLM/SGLang-class deployment running speculative decoding: the main practical takeaway is that *position-level* acceptance depth histograms, already emitted by the verifier, are a strictly better control signal than aggregate acceptance rates. Cheap to prototype in existing serving stacks; complements drafter-choice notes (EAGLE-3, diffusion drafters) rather than replacing them.

## References
- Paper: https://arxiv.org/abs/2612.05252
- Official implementation (Apache-2.0): https://github.com/Alibaba-VELLDEPTH/CurveK
- vLLM Dynamic Speculative Decoding (offline-table baseline): https://docs.vllm.ai/en/latest/features/speculative_decoding/
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.05252
