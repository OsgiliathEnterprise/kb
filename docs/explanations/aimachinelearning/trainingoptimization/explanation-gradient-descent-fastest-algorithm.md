---
title: When Does Gradient Descent Find the Fastest Algorithm? Energy, Dynamics, and
  Catalysis
diataxis: Explanation
domain: ai-machine-learning
topic: training-optimization
source: arXiv (2612.39951)
source_url: https://arxiv.org/abs/2612.39951
date: 2026-12-27
keywords:
- knowledge-base
- training-optimization
- ai-machine-learning
- explanations
---
# When Does Gradient Descent Find the Fastest Algorithm? Energy, Dynamics, and Catalysis

## Overview

When several algorithms can fit the same data, training does not necessarily select the fastest one merely because regularization prefers it. The paper studies bilinear networks and equivariant layers to show how weight decay, optimization dynamics, and discrete interventions jointly determine which zero-error algorithm is found. Matrix multiplication provides a concrete test case: schoolbook multiplication and Strassen's lower-product schemes can both represent a solution.

## Problem Statement

A common intuition is that weight decay should favor the algorithm with the lowest cost. That intuition is incomplete. In the matrix-multiplication setting, saving multiplications can require larger cancelling weights, so standard L2 decay may favor schoolbook multiplication even when a faster scheme exists. Continuous training can also remain trapped in local minima or stall on plateaus.

## Key Contribution

- A thermodynamic analysis of how regularization and factorization depth affect algorithm preference, including an exact crossover across all seven-product 2x2 schemes.
- A proof that, for **n ≥ 2**, depth **L ≥ 3**, width **W ≥ n³**, and weight decay **0 &lt; γ ≤ 1/8**, the balanced schoolbook decomposition remains a local minimum; nearby gradient flow keeps all **n³** multiplications.
- An analysis of small-initialization gradient descent, which can escape through saddle-plateau timing but can also stall on curvature walls.
- A discrete **vacancy catalysis** procedure inspired by crystal vacancies: delete one unit, refit on the unchanged loss, and keep the step only when the objective decreases.

## Technical Approach

The paper distinguishes static preference from learning dynamics. Deep factorized units can change the balanced weight-decay cost, while continuous gradient flow and Adam may behave differently. The catalysis step supplies a discrete escape from a trapped representation without presetting the desired rank. Extensions to SO(3)-equivariant layers test whether the same ideas apply beyond matrix multiplication.

## Results

The authors report recovery of Strassen and 23-product 3x3 schemes without presetting rank. For full SO(3)-equivariant **natural-parity layers up to degree 4**, joint decomposition cuts exact products by **37–47% over active pairs** (**73% over non-zeros**), with **1.6–3.2× speedups** on matched compiled GH200 layers. MACE degree-2 contractions show different figures: **30–58% fewer products**, **1.2–1.7× matched speedups**, or **2.0–2.1× over compiled einsum**.

## Relevance to Our Domain

This is a useful ML-Ops and training-optimization note because it challenges the assumption that regularization alone chooses an efficient algorithm. It motivates evaluating initialization, optimizer dynamics, and discrete search interventions when algorithmic efficiency matters, rather than relying only on weight-decay settings.

## Grounding note
Grounding correction — 2026-12-27: the previous wording generalized the SO(3) figures to all equivariant layers up to degree 4 and omitted Theorem 3's preconditions. The corrected text scopes the 37–47% / 1.6–3.2× figures to natural-parity layers over active pairs and states the theorem conditions (n ≥ 2, L ≥ 3, W ≥ n³, 0 &lt; γ ≤ 1/8).

## References

- Paper: https://arxiv.org/abs/2612.39951
- Code and certified SO(3) factor matrices: https://github.com/wenkaihan-n/fast-so3
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.39951
