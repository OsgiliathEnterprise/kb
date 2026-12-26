---
title: 'Audit Starvation: When Budget-Constrained Oversight of LLM Agents Neglects
  Violation Types, and What Fixes It'
diataxis: How-to Guide
domain: ai-infrastructure
topic: agent-infrastructure
source: 'arXiv: Audit Starvation: When Budget-Constrained Oversight of LLM Agents
  Neglects Violation Types, and What Fixes It (arXiv:2612.41276)'
source_url: https://arxiv.org/abs/2612.41276
date: '2026-12-25'
keywords:
- knowledge-base
- agent-infrastructure
- ai-infrastructure
- how-to
---
# Audit Starvation: When Budget-Constrained Oversight of LLM Agents Neglects Violation Types, and What Fixes It

## Overview

Audit Starvation examines oversight systems where monitors can flag only a limited number of LLM-agent decisions. A fixed audit budget can be consumed by frequent, easily recognized violations while rarer but important violation types receive little or no review. The paper formalizes this starvation problem and compares allocation strategies using both overall recall and worst-type recall.

## Problem Statement

Monitoring pipelines often optimize average detection performance. That objective can hide severe starvation of a rare violation class even when the total number of audits remains fixed. The problem becomes acute when the budget is smaller than the number of decisions that would ideally be reviewed.

## Key Contribution

- A taxonomy of budgeted-oversight violation types.
- An analysis of how fixed audit budgets produce starvation.
- Comparison of robust allocation with fixed-mixture and random baselines.
- Evaluation by overall recall and worst-type recall rather than a single average.

## Technical Approach

The evaluation uses three agentic environments, two worker models, and 10,800 labeled decisions. It compares semantic-entropy and LLM-judge monitors, fitted likelihood-ratio ranking, robust allocation, and random baselines under a fixed budget. The key measurement is whether performance is balanced across violation types, not only whether aggregate recall improves.

## Procedure

1. Define the violation types that oversight must cover.
2. Collect labeled decisions and calibration labels for those types.
3. Score monitor outputs and apply a fixed audit budget.
4. Compare allocation policies using overall recall and worst-type recall.
5. Reject a policy if it improves average recall by starving a rare violation class.

## Results

- With full calibration labels in pooled evaluation, the robust linear program over monitor-score strata recovered the starved type in all environments.
- Its advantage over the best mixture of ranking and random audits was significant only in configurations with severe starvation.
- Selection rules did not improve on a fixed policy.
- Fitted likelihood-ratio ranking caught the judge-missed type less often than random auditing at every tested budget, and aggregate metrics did not reveal this.

## Relevance to Our Domain

This is directly relevant to agent infrastructure and oversight tooling. It provides a practical evaluation checklist for monitoring systems where audit capacity, violation diversity, and rare-event coverage must be balanced.

## References

- Paper: https://arxiv.org/abs/2612.41276
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.41276?fields=title,citationCount,year
