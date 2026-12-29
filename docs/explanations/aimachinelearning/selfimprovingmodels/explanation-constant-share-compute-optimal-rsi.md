---
title: 'Constant Share: Compute-Optimal Recursive Self-Improvement'
diataxis: Explanation
domain: ai-machine-learning
topic: self-improving-models
source: 'arXiv: Constant Share: Compute-Optimal Recursive Self-Improvement (2612.45343)'
source_url: https://arxiv.org/abs/2612.45343
date: '2026-12-29'
keywords:
- knowledge-base
- self-improving-models
- ai-machine-learning
- explanations
---
# Constant Share: Compute-Optimal Recursive Self-Improvement

## Overview

Self-improving systems must decide when to keep rewriting prompts, code or agents and when to stop and deploy. This paper argues that the decision should be governed by a fixed share of a shared model-call budget. Its constant-share rule is simple to apply and has a worst-case optimality result when candidate versions arrive in random order.

## Problem Statement

Improvement and deployment compete for the same total budget of model calls. Running an improvement loop to completion can produce fewer correct answers than making no improvement, and stopping when progress stalls is not a reliable proxy for future value: stalled runs can improve as much in the next round as runs that were already improving.

## Key Contribution

- Proves that, when versions including the initial one arrive in random order, waiting for observed improvements cannot beat the best fixed number of proposed rewrites in the worst case.
- Shows that the useful improvement share depends on the elasticity of accuracy—the percentage gain per 1% increase in checks.
- Introduces a constant-share rule that does not need to observe scores during the run.
- Studies the rule on hundreds of logged runs of prompt optimizers, GEPA and HyperAgents.

## Technical Approach

The rule fixes how much of the total call budget is allocated to improvement rather than adapting that allocation to the run's observed progress. The abstract's example uses a 4% improvement share. The share can be set using separate runs, after which all calls can be priced alike. When only a range of possible elasticities is known, the paper argues that no rule observing only its own run dominates one constant share in the worst case, even with exact accuracy observations at each step.

## Results

With the share set on separate runs, the reported average number of correct answers stays within 1% of the best single share chosen with hindsight at all six tested total budgets. The rule also beats no-improvement, full-run and stall-based baselines, and beats both the no-improvement and full-run baselines again on new models with longer runs. These are author-reported empirical results.

## Relevance to Our Domain

This note clarifies budget allocation for recursive self-improvement. It provides a conceptual stopping rule for agent and prompt-optimization pipelines where unlimited iteration is not necessarily beneficial.

## References

- Paper: https://arxiv.org/abs/2612.45343
- DOI: https://doi.org/10.48550/arXiv.2612.45343
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.45343

## Grounding

Checked on 2026-12-29 against the arXiv abstract page and API record. This is an original synthesis based on the abstract; no full-text reproduction or independent result verification was attempted. Semantic Scholar citation lookup and targeted related-work searches were unavailable.
