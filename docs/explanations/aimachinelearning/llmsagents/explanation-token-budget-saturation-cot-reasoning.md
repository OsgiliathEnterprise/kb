---
title: Token Budget Saturation and Early Detection of Non-Convergent Chain-of-Thought
  Reasoning
diataxis: Explanation
domain: ai-machine-learning
topic: llms-agents
source: arXiv
source_url: https://arxiv.org/abs/2607.21433
date: 2026-07-23
keywords:
- knowledge-base
- llms-agents
- ai-machine-learning
- explanations
---
# Token Budget Saturation and Mechanistic Early Detection of Reasoning Non-Convergence

## Overview

This paper investigates a critical inefficiency in chain-of-thought (CoT) reasoning models: many generations exhaust their token budget without reaching a conclusion, wasting compute on non-convergent reasoning paths. The study characterizes this bimodal convergence behavior empirically and demonstrates that the convergence outcome can be detected early — within the first 50-300 tokens of a thinking chain — using linear probes on internal model activations. This opens the door to early-exit inference and adaptive compute allocation for reasoning models.

## Problem Statement

Modern reasoning models like DeepSeek-R1-Distill-Qwen-7B generate extended chain-of-thought sequences before producing a final answer. However, not all reasoning chains converge:

- Some chains reach a conclusion well within the token budget (converged)
- Others exhaust the entire budget without reaching any conclusion (non-converged)

This bimodal behavior represents a significant waste of compute: non-convergent chains consume the full token budget but produce essentially useless output. If we could detect non-convergence early, we could:

- Terminate wasted generations and reallocate compute
- Dynamically adjust token budgets based on early signals
- Route difficult problems to more capable models

## Key Contribution

- **Empirical characterization of bimodal convergence**: On AIME 1983-2024, converged generations achieve 90.3% accuracy while non-converged ones achieve only 6.6%, with an overall convergence rate of 62.0%
- **Early detection via activation probes**: Linear probes trained on hidden-state activations at token positions 50-300 can predict convergence fate with AUC 0.608 (layer-20, token 150)
- **Signal detectable as early as token 50**: Probes remain reliably above chance even at token 50, suggesting convergence fate is encoded very early in the reasoning process
- **Activation probes outperform behavioral baselines**: Internal representations carry more signal than surface-level metrics like token entropy or repetition statistics
- **Path toward adaptive inference**: Demonstrates feasibility of early-exit inference and compute-aware reasoning

## Technical Approach

The study employs a multi-method approach:

1. **Convergence analysis**: Measured convergence rates and accuracy for converged vs. non-converged generations on AIME math problems
2. **Activation probing**: Trained linear classifiers on hidden-state activations at various token positions (50, 100, 150, 200, 300) and layer depths to predict whether a generation would ultimately converge
3. **Behavioral baselines**: Compared activation probes against surface-level signals (token entropy, repetition statistics)
4. **Statistical validation**: Used permutation testing (100,000 permutations) to assess significance

## Results

| Probe Position | Layer | AUC | Notes |
|---------------|-------|-----|-------|
| Token 50 | Layer 20 | >0.50 | Above chance |
| Token 150 | Layer 20 | 0.608 ± 0.080 | Best result, 5-fold CV |
| Token 300 | Layer 20 | ~0.60 | Signal persists |

Key statistics:
- Converged generations: 90.3% accuracy on AIME
- Non-converged generations: 6.6% accuracy
- Overall convergence rate: 62.0%
- Permutation test p-value: 0.063 (modest signal, limited sample size)

## Relevance to Our Domain

This paper has direct implications for the cost-efficiency of reasoning models. If non-convergent chains can be detected and terminated early, the effective cost per useful answer could decrease substantially. The finding that convergence fate is encoded in early activations suggests that reasoning models "know" whether they're on track much sooner than the final output reveals. This could enable adaptive inference systems that allocate more compute to promising chains and cut losses on doomed ones.

## References

- Paper: https://arxiv.org/abs/2607.21433
- PDF: https://arxiv.org/pdf/2607.21433
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2607.21433
