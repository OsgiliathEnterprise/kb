---
title: Patch-Conditioned Regression Recovery from Partial Success in Coding Agents
diataxis: Explanation
domain: software-engineering
topic: ai-assisted-dev
source: 'arXiv: Patch-Conditioned Regression Recovery from Partial Success in Coding
  Agents (arXiv:2612.41317)'
source_url: https://arxiv.org/abs/2612.41317
date: 2026-12-24
keywords:
- knowledge-base
- ai-assisted-dev
- software-engineering
- explanations
---
# Repair-the-Repair — Evaluating Recovery from Partially Successful Patches

## Overview
Repair-the-Repair, measured by the Patch Conditioned Regression Recovery (PCRR) benchmark, focuses on a state that ordinary SWE-bench scoring hides: the requested fix works, but the patch also introduces a regression. The agent must repair that regression without undoing the original fix.

## Problem Statement
A binary final-patch result can mark a partially successful state as a failure without showing whether the agent can recover from it. Recovery depends on both obligations at once: preserve the intended fix and resolve the regression. Outcomes can also differ between partial-success states arising from the same issue.

## Key Contribution
- **67 behaviorally verified partial-success states** derived from **43 SWE-bench issues**.
- States collected from natural agent outputs and trajectories across three model families.
- A PCRR evaluation with two explicit obligations: target-fix preservation and regression repair.
- Two recovery conditions and Recovery@1 as the main recovery metric.

## Technical Approach
The benchmark starts from a patch that already achieves the target fix but leaves a verified regression. A recovery attempt is assessed against both behaviors, rather than against final SWE-bench resolution alone. Fourteen issues contribute more than one partial-success state, allowing state-dependent outcomes to be examined.

## Results
- Recovery@1 ranges from **11.9% to 23.9%** across the evaluated model families and conditions.
- Models more often preserve the target fix while leaving the regression unresolved than repair the regression at the cost of losing the target fix.
- Exposing both obligations consistently improves regression repair, but target preservation and complete recovery remain model-dependent.
- Results vary across states from the same issue, showing that issue-level aggregates are insufficient.

## Relevance to Our Domain
Coding-agent evaluation should include intermediate patch states, regression recovery, and preservation of earlier fixes. This complements pass@1 or resolved/not-resolved metrics with a more detailed recovery analysis.

## References
- Paper: https://arxiv.org/abs/2612.41317
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.41317
