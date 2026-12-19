---
title: Predicting End-to-End Fine-Tuning Time for Generative Language Models
diataxis: Explanation
domain: ai-machine-learning
topic: ml-ops
source: 'arXiv: Predicting End-to-End Fine-Tuning Time for Generative Language Models
  (arXiv:2612.02766)'
source_url: https://arxiv.org/abs/2612.02766
date: 2026-12-04
keywords:
- knowledge-base
- ml-ops
- ai-machine-learning
- explanations
---
# Predicting End-to-End Fine-Tuning Time for Generative Language Models

## Overview

As organizations adopt the "AI Factory" paradigm — GPU clusters as production infrastructure for fine-tuning generative language models (LLMs and SLMs) — unpredictable training duration becomes an operational bottleneck under GPU scarcity and high compute cost. This paper by Beleza, Lima, Carvalho, dos Santos and Cardoso explains why analytical estimates fail on real shared clusters and presents a machine-learning methodology that predicts end-to-end fine-tuning job duration from features known *before* job dispatch, reaching R² = 0.98 on production data.

## Problem Statement

Estimating GLM fine-tuning duration is multifactorial: model size, dataset characteristics, hardware, and fine-tuning configuration all interact. Real pipelines add **orchestration overheads** — model loading, periodic evaluation, checkpointing — that consume wall-clock time but are invisible to FLOP-based analytical models. Worse, jobs run on shared multi-tenant clusters where contention makes even the compute portion variable. The authors' best analytical baseline reaches only R² = 0.31 (MAE = 12.41 h) against production runs spanning 1.6–172.4 hours (mean 23.43 h).

## Key Contribution

- **A pre-dispatch feature set** covering model, dataset, hardware, and fine-tuning configuration — everything known at submission time, no runtime instrumentation required.
- **Engineered features that expose orchestration overheads**: loading, evaluation, and checkpointing costs are modeled explicitly rather than absorbed into noise.
- **A gradient-boosting predictor (CatBoost)** compared against linear regressors and analytical baselines under 5-fold cross-validation.

## Results

| Method | R² | MAE |
|---|---|---|
| Best analytical baseline | 0.31 | 12.41 h |
| Best ML predictor (CatBoost) | **0.98** | **1.71 h** (median AE 0.51 h) |

On a job fleet averaging ~23 hours, cutting the typical estimate error from ~12 h to under 2 h changes what capacity planning is possible: queueing decisions, SLA commitments, and GPU reservations can all be made at dispatch time.

## Relevance to Our Domain

This is the training-side twin of the KB's serving-side performance-prediction work (ServeCast for LLM serving throughput/latency from microbenchmarks). Both share the same design insight: predict *before dispatch* from configuration-level features, and model the overheads that analytical models ignore. For teams running fine-tuning queues on shared clusters, a sub-2-hour MAE duration predictor (1.71 h; median AE 0.51 h) is the enabling component for fair scheduling, cost allocation, and SLO-aware admission.

## References

- Paper: https://arxiv.org/abs/2612.02766
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.02766
- Related KB notes: `cloud-infrastructure/llm-serving/` ServeCast (serving-side prediction), `ai-machine-learning/ml-ops/` CAFO
