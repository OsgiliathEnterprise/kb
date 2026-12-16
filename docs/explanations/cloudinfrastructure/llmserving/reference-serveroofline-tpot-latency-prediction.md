---
title: ServeRoofline — TPOT Latency Prediction Methods and ServeRoofline-Bench
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: Estimating LLM Serving Latency Near and Beyond the Training Data:
  TPOT Prediction with Roofline Bounds, Learned Corrections and Rescaling (arXiv:2612.25078)'
source_url: https://arxiv.org/abs/2612.25078
date: 2026-12-16
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# ServeRoofline — TPOT Latency Prediction Methods and ServeRoofline-Bench

## Overview
Reference for estimating time-per-output-token (TPOT) in batched LLM serving without running the stack. ServeRoofline packages four prediction methods — an analytic roofline bound, learned corrections, learned end-to-end models, and one-shot rescaling — evaluated against InferenceX-style hardware/software/workload metadata, and releases ServeRoofline-Bench (11 GPUs) as a common evaluation surface for hardware selection and capacity planning.

## Problem Statement
TPOT estimates support hardware selection and capacity planning, but a vendor-published roofline bound is too loose for new hardware or attention designs, and purely learned models are cheap only *near* their training data. The open question is which method remains honest once you step outside the benchmark distribution.

## Method Matrix

| Method | Inputs | Median error (near-training) | Behavior beyond training data |
|---|---|---|---|
| Roofline bound (public specs only) | vendor specs | 68.5% (loose, direction only) | Valid but uninformative |
| Learned corrections on bound | InferenceX features + bound | 11.7–12.4% | Overestimates on 9/10 held-out cells when fit on InferenceX alone |
| Learned end-to-end (no bound) | InferenceX features | 11.7–12.4% | Same distribution-shift failure |
| +530 cross-site runs added | mixed sites | — | Cuts unseen-GPU median error 63% → 11.5% |
| One-shot rescaling | bound + one short run on target GPU | — | Median &lt;7% on all NVIDIA GPUs; 21.7–23.3% on AMD MI350X |

## Key Parameters & Findings
- **Evaluation corpus**: 3,286 held-out InferenceX runs — GPUs, model families, attention designs, context lengths all disjoint from training.
- **ServeRoofline-Bench**: 11-GPU benchmark, metadata + source release; serves as shared evaluation surface and selection-support tool.
- **Roofline form**: TPOT bound is the larger of the per-token weight-transfer and compute bounds, divided by an MFU-style utilization fitted on benchmark runs.
- **Distribution-shift lesson (counterintuitive)**: adding the roofline bound as a *feature* does **not** improve in-distribution accuracy over a bound-free learned model — the bound earns its keep only under shift, by pinning predictions to physical hardware limits so they don't collapse to a benchmark-specific average.
- **Practical sweet spot off the grid**: a single short local run on the target GPU, rescaling the physical bound, matches cross-site generalization at the fraction of the cost — and beats it on same-vendor, new-architecture GPUs.
- **AMD caveat**: one-shot rescaling stays at ~22–23% on MI350X — the rescaling transfer degrades across vendor ecosystems.

## Relevance to Our Domain
Gives our llm-serving notes a decision table for latency estimation: never trust InferenceX-fit corrections off-distribution; use one-shot rescaling when evaluating a target GPU you can touch; treat the analytic bound as a sanity floor, not an estimator. ServeRoofline-Bench is a candidate fixture for our own serving-capacity regressions.

## References
- Paper: https://arxiv.org/abs/2612.25078
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.25078
- Related: InferenceX (SFU SysML), NVIDIA inference-perf, vLLM benchmarking guides
