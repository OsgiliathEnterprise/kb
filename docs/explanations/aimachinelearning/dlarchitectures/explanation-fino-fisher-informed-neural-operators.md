---
title: Fisher-Informed Neural Operators for PDE-Constrained Inversion
diataxis: Explanation
domain: ai-machine-learning
topic: dl-architectures
source: arXiv
source_url: https://arxiv.org/abs/2612.41307
date: 2026-12-24
keywords:
- knowledge-base
- dl-architectures
- ai-machine-learning
- explanations
---
# Fisher-Informed Neural Operators for PDE-Constrained Inversion

## Overview

Neural surrogates can reduce the cost of repeated high-dimensional PDE forward solves, but a surrogate that is accurate in an L2 sense may still produce poor parameter estimates in an inverse problem. Fisher-Informed Neural Operators (FINO) address this by supervising the surrogate's Jacobian along directions that matter for maximum-likelihood estimation.

## Problem Statement

Scientific inverse problems often require many evaluations of an expensive PDE forward model. Using a neural surrogate as that forward model is attractive, but small observation or function errors can translate into large errors in recovered parameters. The paper therefore targets derivative information, not just pointwise prediction accuracy.

## Key Contribution

- A derivative-informed neural operator trained using leading eigenvectors of an amortized Fisher information matrix.
- Randomized SVD supplies an efficient set of Fisher-information directions.
- The analysis connects Fisher directions with maximum-likelihood recovery and with the effective rank, spectral truncation, and conditioning of the inverse-problem Jacobian.
- Evaluation covers seven inverse problems: Darcy flow, Navier–Stokes at different Reynolds numbers, Burgers at multiple grid resolutions, and seismic imaging.

## Technical Approach

FINO minimizes observation error by gradient-based inversion while training the surrogate with derivative supervision only along directions relevant to maximum-likelihood optimization. The additional offline computation can be amortized across repeated inversions. The method is intended to help when inverse sensitivity spans many parameter directions.

## Results

- On Navier–Stokes at Re=100, FINO reduced mean parameter RMSE by 42.8% relative to an FNO trained only with L2 loss.
- FINO achieved lower RMSE than all five reported baselines in that setting.
- Controlled spectral-decay experiments support the proposed mechanism, and training-set sweeps indicate that informative supervision directions can improve recovery from fewer training examples.

## Relevance to Our Domain

This connects neural operators, PDE-constrained inversion, and ML-Ops for scientific computing. It is especially relevant to workflows that replace numerical solvers with learned surrogates while still requiring reliable parameter recovery.

## References

- Paper: https://arxiv.org/abs/2612.41307
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.41307?fields=title,citationCount,year
