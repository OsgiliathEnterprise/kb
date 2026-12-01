---
title: 'ServeCast: Predicting LLM Serving Throughput and Latency Across Models from
  Microbenchmarks'
diataxis: How-to Guide
domain: cloud-infrastructure
topic: llm-serving
source: arXiv
source_url: https://arxiv.org/abs/2611.37708
date: 2026-11-30
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- how-to
---
# ServeCast: Predicting LLM Serving Throughput and Latency Across Models from Microbenchmarks

## Overview

ServeCast is a performance model that predicts LLM serving throughput, TTFT and TPOT for *any* candidate model on a given GPU — without benchmarking that model on that GPU. Its parameters split into an explicit part (LLM architecture + GPU clock/memory bandwidth) and a small calibrated part (three timing coefficients fitted from microbenchmarks), which is what makes cross-model transfer possible: change the model, keep the coefficients. Open source at github.com/servecast/servecast. (25 pages, 15 tables; arXiv:2611.37708, cs.PF/cs.DC, 27 Nov 2026.)

## Problem Statement

Deciding how to deploy an LLM means predicting throughput and latency under varying load. Benchmarking every candidate model on every GPU is expensive, and the prediction problem is hard because of continuous batching and request contexts that evolve over time. Existing simulators (e.g., Vidur) need calibration per model/GPU pair.

## How To Use It

1. **Characterize the target GPU** — clock frequency and memory bandwidth are explicit inputs to the model.
2. **Run microbenchmarks once per GPU** — fit ServeCast's three timing coefficients from small, cheap measurements (no full workload benchmark needed).
3. **Add each candidate LLM by its architecture parameters** — the explicit part of the model describes the network, so adding a new model is parameter substitution, not re-profiling.
4. **Simulate your workload** — ServeCast follows requests with variable prompt and output lengths through admission, prefill, and decode under limited GPU memory, producing throughput / TTFT / TPOT predictions per load point.
5. **Transfer across models** — to predict a different LLM on the same GPU, update the explicit architecture parameters and *keep* the timing coefficients fitted on a different LLM; no re-profiling is required.

## Results

Evaluated across three GPUs, six LLMs, and three trace-derived workloads, compared against Vidur:

| Metric | ServeCast (calibrated) | Vidur (calibrated) |
|--------|------------------------|--------------------|
| MAPE, mean request throughput | **6.4%** | 8.9% |
| MAPE, TTFT | **11.9%** | 25.0% |
| MAPE, TPOT | **7.5%** | 8.6% |

Under cross-model transfer (coefficients carried over from a different LLM), ServeCast's throughput and TPOT errors stay comparable to Vidur — which requires per-model/GPU calibration — while its aggregate TTFT predictions remain more accurate. TTFT is the metric where naive transfer usually breaks, which makes this the headline result.

## Relevance to Our Domain

- Complements our *ROCm InferaSim* note (anchor-based prediction for AMD GPUs): same goal — replace exhaustive benchmarking with a small measured anchor set plus structural parameters — but ServeCast's explicit architecture/GPU parameterization is what enables zero-reprofiling model swaps.
- Useful input for fleet configuration decisions (cf. FleetSieve, Smart Model Routing): before committing GPU-hours to a candidate model, predict its serving envelope from microbenchmarks alone.
- The admission/prefill/decode decomposition with memory limits matches the structure of our prefill-decode disaggregation notes (Callo, EPD trade-offs).

## References

- Paper: https://arxiv.org/abs/2611.37708
- Code: https://github.com/servecast/servecast
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.37708
- Related KB notes: [ROCm InferaSim](../../../explanations/cloudinfrastructure/llmserving/reference-rocm-inferasim.md), [LEDGE edge serving simulator](../../../explanations/cloudinfrastructure/llmserving/reference-ledge-edge-llm-serving-simulator.md)
