---
title: 'DESA: Delivered-Energy Spectral Allocation for Merging Reinforced Experts'
diataxis: Explanation
domain: ai-machine-learning
topic: training-optimization
source: arXiv (2612.39741)
source_url: https://arxiv.org/abs/2612.39741
date: 2026-12-23
keywords:
- knowledge-base
- training-optimization
- ai-machine-learning
- explanations
---
# DESA: Delivered-Energy Spectral Allocation for Merging Reinforced Experts

## Overview
DESA addresses model merging for experts updated through reinforcement learning with verifiable rewards (RLVR). It treats the distribution of update energy across experts as an explicit design variable rather than assuming that a shared spectral representation is enough.

## Problem Statement
Model merging can combine experts without retraining or increasing inference cost, but methods developed for supervised fine-tuning do not necessarily account for RLVR updates. The paper identifies apparent sparsity under low-precision representation and substantial heterogeneity in expert update energy as properties that can make existing spectral allocations unreliable.

## Key Contribution
- Observation that RLVR task vectors have heterogeneous delivered energy across experts.
- DESA, a spectral merging method that reallocates expert-level delivered energy while preserving a shared spectral frame.
- Controlled budget equalization across experts and retention floors for experts whose capabilities are sensitive to reduced allocation.
- Evaluation across language and vision-language RLVR expert pools.

## Technical Approach
DESA changes how merging energy is assigned across experts instead of relying on a supply-determined allocation. Budget equalization limits excessive concentration, while retention floors prevent some experts from being under-allocated.

## Results
The abstract reports that DESA consistently outperforms strong baselines in average accuracy and recovery across both language and vision-language RLVR expert pools. It does not provide a numerical aggregate in the abstract, so no additional benchmark value is inferred here. Code is released at https://github.com/bjzhb666/DESA.

## Relevance to Our Domain
This is relevant to training optimization and post-training workflows: merging RL-trained experts may be possible without retraining, but the allocation of update energy must be handled explicitly. It complements notes on model merging and RLVR post-training.

## References
- Paper: https://arxiv.org/abs/2612.39741
- Code: https://github.com/bjzhb666/DESA
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.39741?fields=title,citationCount,year (citationCount=0 at lookup)
