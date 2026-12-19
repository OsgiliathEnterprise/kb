---
title: 'How Harnesses Reshape Agentic Search: Training Stateless Large Reasoning Models
  for Stateful Search'
diataxis: Explanation
domain: ai-machine-learning
topic: agent-architecture
source: 'arXiv: How Harnesses Reshape Agentic Search: Training Stateless Large Reasoning
  Models (arXiv:2611.39796)'
source_url: https://arxiv.org/abs/2611.39796
date: 2026-12-01
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- explanations
---
# How Harnesses Reshape Agentic Search: Training Stateless Large Reasoning Models for Stateful Search

## Overview
Agentic search requires reasoning over evidence accumulated across many interactions, but the underlying language model is stateless across invocations. H-Search proposes a joint design of a **stateful search harness** and **decision-level policy training**: multi-turn search is decomposed into self-contained decisions, each conditioned on an explicit structured state, so that the same state-conditioned decision becomes the basic unit of both execution and supervision.

## Problem Statement
Two gaps in current agentic-search practice:
1. **Context growth problem.** Carrying full interaction histories across turns lets context grow, which obscures earlier evidence and forces the model to reconstruct search progress at every decision.
2. **Supervision gap.** When post-training relies solely on final outcomes, training provides limited corrective feedback — intermediate errors go unaddressed and can reinforce flawed reasoning or redundant actions.

## Key Contribution
- A harness that organizes multi-turn search into self-contained decisions: each model invocation conditions on the current structured state, with cross-turn dependencies preserved through explicit state transitions rather than raw history.
- **Harness-grounded on-policy self-distillation**: a frozen copy of the initial model uses privileged information about evidence coverage and termination readiness to provide dense token-level guidance along student-generated trajectories. At inference time the policy runs in the same harness *without* privileged information or teacher access.
- The state-conditioned decision is the shared unit of execution and supervision — this is what makes dense, decision-level training possible at all.

## Technical Approach
The design separates state management (harness) from decision making (policy). The harness maintains a structured representation of search progress (evidence collected, coverage, termination readiness); the model sees only that state plus the current query and produces one decision. Training uses on-policy rollouts of the student inside the harness; the frozen teacher — which additionally sees evidence-coverage and termination-readiness signals the student doesn't have at inference — scores tokens along the student's own trajectories, yielding dense token-level signal instead of a single outcome reward.

## Results
Across five open-domain benchmarks over Wikipedia, H-Search with a **27B backbone achieves 79.8% average recall**, outperforming evaluated same-backbone baselines by at least **11.2 percentage points**. The result demonstrates the potential of coupling explicit search-state management with supervision at the level of individual decisions.

## Relevance to Our Domain
This fits squarely in our agent-harness literature (anatomy of an agent harness, agentic harness engineering beta): it is a concrete example of the thesis that *harness design and model training are co-design problems*. The pattern — externalize state into a structured block, make each invocation a self-contained decision, supervise at decision granularity — generalizes to any long-horizon tool-using agent, and the privileged-teacher self-distillation recipe is reusable for post-training search agents without inference-time teacher cost.

## References
- Paper: https://arxiv.org/abs/2611.39796
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.39796
- Related work: Harness-1 — RL for search agents with stateful cognitive offloading (arXiv 2606.02373); RE-Searcher (arXiv 2509.26048)
