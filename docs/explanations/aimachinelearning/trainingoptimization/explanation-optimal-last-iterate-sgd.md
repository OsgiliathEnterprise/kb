---
title: Optimal Last-Iterate Rates for Strongly Convex Stochastic Gradient Descent
diataxis: Explanation
domain: ai-machine-learning
topic: training-optimization
source: arXiv (2612.41420)
source_url: https://arxiv.org/abs/2612.41420
date: 2026-12-24
keywords:
- knowledge-base
- training-optimization
- ai-machine-learning
- explanations
---
# Optimal Last-Iterate Rates for Strongly Convex Stochastic Gradient Descent

## Overview

This short theoretical paper establishes an optimal anytime convergence rate for the last iterate of stochastic gradient descent on nonsmooth, strongly convex functions with predetermined step sizes. The rate is `(log t)/t`, and it holds for both deterministic and stochastic subgradients.

## Problem Statement

Convergence guarantees for optimization often focus on averaged iterates or require restrictive assumptions. The paper addresses the last iterate specifically and asks what rate is optimal when the step sizes are fixed in advance and the guarantee must hold over time.

## Key Contribution

- Proves that the optimal dimension-free anytime rate for the last iterate is `(log t)/t`.
- Covers nonsmooth strongly convex objectives.
- Includes both deterministic and stochastic subgradient settings.

## Technical Approach

The contribution is a convergence theorem rather than an implementation guide. The abstract does not provide the proof construction or a step-by-step algorithm; it identifies the setting, the anytime guarantee, and the optimal rate.

## Results

The result is theoretical: no numerical benchmark or empirical training comparison is reported in the abstract. Its importance is the tight rate and the dimension-free, anytime formulation for last-iterate SGD.

## Relevance to Our Domain

This note fits training-optimization coverage because convergence rates are a core part of understanding gradient-based learning. It also clarifies why last-iterate analysis is distinct from averaged-iterate analysis and why step-size assumptions matter.

## References

- Paper: https://arxiv.org/abs/2612.41420
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.41420?fields=title,citationCount,year
