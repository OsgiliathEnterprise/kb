---
title: 'When and Why Muon Wins: A Complexity-Theoretic Separation from SGD'
diataxis: Explanation
domain: ai-machine-learning
topic: training-optimization
source: 'arXiv: When and Why Muon Wins: A Complexity-Theoretic Separation from SGD
  (arXiv:2611.41906)'
source_url: https://arxiv.org/abs/2611.41906
date: 2026-12-01
keywords:
- knowledge-base
- training-optimization
- ai-machine-learning
- explanations
---
# When and Why Muon Wins: A Complexity-Theoretic Separation from SGD

## Overview
Muon (MomentUm Orthogonalized by Newton-Schulz), the matrix-sign optimizer that has become a default choice for LLM pretraining since its October 2024 introduction, had strong empirical gains but no rigorous theoretical explanation — under classical assumptions SGD is already minimax optimal, so no worst-case improvement should be possible. This paper closes that gap: it identifies the exact regime in which Muon provably beats SGD and quantifies the speedup as a function of a single measurable property of the gradient noise.

## Problem Statement
Under the standard Euclidean smoothness plus finite-variance assumptions, SGD achieves minimax-optimal complexity, leaving no room for any worst-case improvement by another first-order method. Yet Muon consistently accelerates LLM pretraining empirically. The missing piece was a formulation that respects the *matrix structure* of neural network parameters instead of flattening them into Euclidean space.

## Key Contribution
- **A structural reformulation**: smooth matrix optimization measured in the operator norm, stationarity measured by the nuclear norm, and stochastic gradient noise whose covariance is bounded by a positive semidefinite matrix Σ². In this framework a strict complexity separation between Muon and SGD emerges.
- **Matching upper and lower bounds for all three methods**: Muon's bounds carry no explicit dimension factors, while vanilla SGD and SGD with momentum (SGDM) provably suffer dimension penalties — an order-*m* slowdown in the deterministic term and an order-*m*·χ(Σ) slowdown in the stochastic term, where *m* is the smaller matrix dimension.
- **A single explanatory quantity**: χ(Σ) = m‖Σ‖²_F / ‖Σ‖²_* ∈ [1, m], which characterizes the spectral concentration of the gradient noise. The Muon speedup over SGD/SGDM ranges from Θ(m) under isotropic noise to Θ(m²) under spectrally concentrated noise.
- **Empirical validation across CNNs and LLMs up to 7B**: LLM layers exhibit strong spectral noise concentration, exactly where Muon substantially accelerates pretraining; CNN layers remain nearly isotropic, where the performance gap indeed vanishes.

## Technical Approach
The argument proceeds in two steps. First, the optimization problem is re-expressed so that geometry matches parameter structure: updates are compared by operator norm rather than Euclidean norm, and progress toward stationarity is measured by how fast the nuclear norm of the gradient shrinks. The stochastic term is handled with a matrix-valued noise bound (Σ²) instead of a scalar variance. Second, matching upper bounds (algorithm analysis) and lower bounds (hard-instance constructions) are proved for Muon, SGD, and SGDM in this regime. The ratio between the two methods' complexities is governed entirely by χ(Σ): when gradient-noise energy is spread uniformly across singular directions (isotropic), Muon wins by a factor of *m*; when noise concentrates on few directions (as LLM layers produce), it wins by *m*².

## Results
- Provable speedup of Muon over SGD/SGDM: Θ(m) isotropic → Θ(m²) spectrally concentrated noise, with matching lower bounds ruling out any better worst-case guarantee for Euclidean updates.
- Experiments on CNNs and LLMs up to 7B parameters confirm the theory's prediction layer-by-layer: measured spectral concentration in LLM layers predicts where Muon accelerates pretraining; the gap vanishes in isotropic (CNN-like) layers.

## Relevance to Our Domain
This is the theoretical backbone for a practical decision every LLM training team now faces: *when does Muon actually help?* The answer — measure χ(Σ), the spectral concentration of your gradient noise — turns an empirical folklore into a diagnostic. For our training-optimization coverage it complements practical notes on optimizers and RL post-training by explaining why matrix-sign updates are structural (not heuristic) for transformer weights, and it predicts that non-matrix workloads (vision convolutions, embedding tables treated as vectors) should stay on AdamW/SGD.

## References
- Paper: https://arxiv.org/abs/2611.41906
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.41906
- Related work: Muon is Scalable for LLM Training (arXiv 2502.16982); The Newton–Muon Optimizer (arXiv 2604.01472); Keller Jordan's original Muon write-up (kellerjordan.github.io/posts/muon)
