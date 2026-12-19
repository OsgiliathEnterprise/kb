---
title: 'CATCH: Counterfactual Assessment of Trajectory Context Handling for Long-Horizon
  Agents'
diataxis: Explanation
domain: ai-machine-learning
topic: llm-evaluation
source: 'arXiv: CATCH: Counterfactual Assessment of Trajectory Context Handling for
  Long-Horizon (arXiv:2612.15367)'
source_url: https://arxiv.org/abs/2612.15367
date: 2026-12-15
keywords:
- knowledge-base
- llm-evaluation
- ai-machine-learning
- explanations
---
# CATCH: Counterfactual Assessment of Trajectory Context Handling for Long-Horizon Agents

## Overview
Chen, Li, Jiang & Wo (Beihang / SJTU / Renmin, arXiv:2612.15367, accepted at AAAI 2027) propose **CATCH**, an access-aware benchmark that tests whether an agent's context-management route actually preserves the multi-event state needed for a *later*, not-yet-known action. It reframes context management as preserving **actionable, decision-relevant state under late-bound requests**, not as token reduction or isolated-fact recall.

## Problem
Long-horizon agents must decide what to retain *before* knowing which parts of an evolving trajectory will matter. Existing long-context and memory evaluations either reveal the query during evidence selection or score only the final outcome, so they cannot separate three distinct failures: state unavailability, failed readout, and incorrect state-to-action execution.

## Key Contribution
- **CATCH-Compose** core suite: each route commits what will remain accessible *before* a late-bound probe is revealed (commit-then-reveal discipline).
- Every item is a **length-matched counterfactual pair** whose variants differ in exactly one necessary event, forcing different required states and actions; **Paired Compositional Success (PCS)** credits a route only when *both* variants recover both state and action.
- Scale: fourteen routes, three access envelopes, eight relation families, trajectories of **32K–128K tokens**.

## Results: three separated bottlenecks
- **Availability**: routes that fix the active context *before* the probe reach only **0–26.3% PCS** on the source-native split, while post-probe raw-history retrieval reaches **81.3–98.8%** — pre-committing context destroys most needed state.
- **Readout**: on Fresh Semantic-Hard, lexical and dense retrieval drop to **13.8–21.3%**, whereas a single generated-query route hits **86.3%** — raw access alone does not guarantee semantic readout.
- **Actionability**: structured-memory routes recover far more state-correct pairs than state-*and*-action-correct pairs; actionable memory must also preserve the **decision rule** mapping state to action.

## Relevance to Our Domain
For agent infrastructure and memory-system design, CATCH gives an actionable triage: measure availability, readout, and actionability separately, because each has a different fix (defer commitment vs. query-generation vs. storing decision rules with facts). The counterfactual-pair construction is a reusable eval-design pattern for our own agent benchmarks.

## Metadata (verified 2026-12-15)
- Submitted: 2026-12-09 (v1), cs.AI, license CC BY 4.0; accepted at AAAI 2027 (incl. supplementary cross-model and tool-use evaluations)
- DOI: https://doi.org/10.48550/arXiv.2612.15367
- Authors: Jinhao Chen* , Xinyu Li* (co-first), Qinyi Jiang, Tianyu Wo (corresponding) — Beihang / SJTU / Renmin

## Design pattern takeaway
The **commit-then-reveal** discipline is the transferable eval-design idea: any memory/context pipeline claim should be tested by committing the retained state *before* the probe exists, otherwise the evaluation silently leaks the query into the selection step.

## References
- Paper: https://arxiv.org/abs/2612.15367
- HTML full text: https://arxiv.org/html/2612.15367v1
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.15367
