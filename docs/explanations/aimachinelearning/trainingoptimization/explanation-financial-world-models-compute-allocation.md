---
title: Learning to Trade Efficiently with Financial World Models — compute allocation
diataxis: Explanation
domain: ai-machine-learning
topic: training-optimization
source: arXiv
source_url: https://arxiv.org/abs/2612.41421
date: 2026-12-28
keywords:
- knowledge-base
- training-optimization
- ai-machine-learning
- explanations
---
# Learning to Trade Efficiently with Financial World Models

## Overview

LeJEPA-WM investigates whether a fixed compute budget is better spent learning a predictive world model or directly learning a trading policy. The proposed system first predicts frozen market representations autoregressively, then trains a lightweight policy head to maximize portfolio Sharpe ratio net of transaction costs.

## Problem Statement

Financial decision-making has a very low signal-to-noise ratio even though the downstream objective and supervision are known. Direct policy training may therefore be a poor use of limited computation. The practical question is how to allocate compute between task-agnostic prediction and task-specific action learning.

## Key Contribution

- Derives an optimal compute-allocation criterion using local gradient estimation.
- Shows that separating predictive learning from policy learning can be computationally advantageous even without improving the task-specific signal-to-noise ratio.
- Introduces LeJEPA-WM, which predicts pretrained, frozen market representations and then learns a lightweight portfolio policy.

## Technical Approach

The world model generates predictions over time in frozen representation space. A separate policy head uses those predictions to optimize portfolio performance after transaction costs. The paper's allocation analysis compares this two-stage route with direct task supervision, rather than assuming that more predictive learning automatically improves trading outcomes.

## Results

Across ten years of backtesting with a robust transaction-cost model, the approach achieves higher out-of-sample Sharpe ratios than direct supervision and a return-prediction baseline at a fraction of their training compute at the largest evaluated budgets. The abstract does not report exact Sharpe values or a universal compute threshold; those should be read in the full paper before drawing general conclusions.

## Relevance to Our Domain

The note connects world-model learning with ML operations and training optimization: compute should be allocated according to the decision objective, and predictive performance alone is not sufficient evidence of downstream value. The financial results are domain-specific backtests, not a general guarantee for other tasks.

## References

- Paper: https://arxiv.org/abs/2612.41421
- PDF: https://arxiv.org/pdf/2612.41421
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.41421
