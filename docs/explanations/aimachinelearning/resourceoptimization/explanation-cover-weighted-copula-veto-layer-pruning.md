---
title: 'CoVeR: Correlation-Aware Layer Pruning with a Weighted Copula Veto'
diataxis: Explanation
domain: ai-machine-learning
topic: resource-optimization
source: arXiv
source_url: https://arxiv.org/abs/2612.17189
date: 2026-12-14
keywords:
- knowledge-base
- resource-optimization
- ai-machine-learning
- explanations
---
# CoVeR: Correlation-Aware Layer Pruning with a Weighted Copula Veto

## Overview
Layer skipping is the cheapest form of LLM compression: drop entire transformer blocks at inference time and save latency and memory without touching weights. The weak link is the *importance score* used to decide which layers to drop. Existing scores are mostly heuristic, and — crucially — they are aggregated **independently per layer**, which lets a proxy metric silently compensate for another metric's failure: a layer that looks disposable on one axis can be rescued or condemned by a correlated second axis without anyone noticing the redundancy. CoVeR addresses this by modeling the *joint* behavior of multiple complementary importance metrics with a weighted Archimedean copula, and using a "veto" mechanism so no single correlated metric can dominate the pruning decision.

## Problem Statement
Per-layer, independence-assuming importance aggregation produces unstable pruning policies. Because importance proxies (sensitivity, redundancy, attention-collapse, etc.) are correlated, independent aggregation double-counts shared evidence and hides which metric is actually driving a keep/drop decision — leading to pruning schedules that look good on the calibration data and collapse on out-of-domain tasks.

## Key Contribution
- A **weighted Archimedean copula** formulation that captures inter-metric correlations explicitly, instead of assuming importance signals are independent.
- A **veto strategy**: a layer can only be pruned when the copula-aggregated evidence does not contradict any strongly-weighted metric — preventing cross-metric compensation.
- **Sensitivity calibration** that adapts the aggregation to the specific calibration corpus and the compression budget at hand, rather than fixing thresholds a priori.
- Evaluation across model scales and domains: CoVeR improves over **LLM-Pruner**, **ShortGPT**, and a **layer-removal** baseline, with especially notable gains on **LongBench**.

## Technical Approach
Several complementary per-layer importance metrics are computed on a calibration corpus. Their joint distribution is modeled with a weighted Archimedean copula — a compact way to represent dependence without a full multivariate density — and metric weights plus sensitivity are calibrated to the target compression ratio and data. Pruning then proceeds by aggregating the calibrated, dependence-aware evidence and pruning layers that survive the veto test. Because the copula parameters are fitted per corpus/budget, the same pipeline adapts across scales and task domains.

## Results
- Consistent improvement over LLM-Pruner, ShortGPT, and naive layer removal across model sizes and task domains.
- Largest reported margin on LongBench (long-context evaluation), where independence-assuming heuristics degrade most — consistent with the paper's claim that long-context ability is exactly what careless layer dropping destroys.

## Relevance to Our Domain
For serving fleets and edge/on-prem deployments, layer-level pruning is an attractive knob because it is weight-preserving and reversible per request class. CoVeR's practical message for ML-Ops: choose *multiple orthogonal* importance proxies, model their correlation before aggregating, and always validate pruning policies on long-context benchmarks rather than perplexity alone. Cross-link: resourceoptimization notes on quantization/KV-cache strategies — copula-veto pruning composes with them.

## References
- Paper: https://arxiv.org/abs/2612.17189 (arXiv:2612.17189, cs.CL, submitted 2026-12-10)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.17189
- Baselines: LLM-Pruner, ShortGPT
