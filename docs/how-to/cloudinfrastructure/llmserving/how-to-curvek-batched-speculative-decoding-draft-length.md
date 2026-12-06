---
title: 'CurveK: Throughput-Curve Estimation for Batched Speculative Decoding'
diataxis: How-to Guide
domain: cloud-infrastructure
topic: llm-serving
source: arXiv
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

## Relevance to Our Domain
Directly applicable to any vLLM/SGLang-class deployment running speculative decoding: the main practical takeaway is that *position-level* acceptance depth histograms, already emitted by the verifier, are a strictly better control signal than aggregate acceptance rates. Cheap to prototype in existing serving stacks; complements drafter-choice notes (EAGLE-3, diffusion drafters) rather than replacing them.

## References
- Paper: https://arxiv.org/abs/2612.05252
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.05252
