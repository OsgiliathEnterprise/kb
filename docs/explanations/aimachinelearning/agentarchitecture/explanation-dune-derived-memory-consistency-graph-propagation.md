---
title: 'DUNE: Keeping Derived Memories Consistent with Changing Facts'
diataxis: Explanation
domain: ai-machine-learning
topic: agent-architecture
source: 'arXiv: DUNE: Keeping Derived Memories Consistent with Changing Facts (arXiv:2612.03740)'
source_url: https://arxiv.org/abs/2612.03740
date: 2026-12-03
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- explanations
---
# DUNE: Keeping Derived Memories Consistent with Changing Facts

## Overview

DUNE (Derived memory Updating through Networked Evidence) tackles a failure mode of long-term agent memory that most update research ignores: when one stored fact changes, the *downstream conclusions* built on it go stale even though nobody ever wrote down their updated values. The paper formalizes this as **derived memory maintenance** — an analogy to materialized views and incremental view maintenance in databases — and introduces DRM-bench, a 3,200-scenario benchmark for measuring it.

## Problem Statement

Agent-memory research increasingly focuses on replacing an obsolete fact with its updated value ("user's email changed from X to Y"). But a single stored fact usually supports many downstream artifacts: conclusions, answers, plans, and recommendations *derived* from it. When the source changes, those derived memories can silently remain wrong — and their corrected values are never explicitly stated anywhere, so no simple overwrite finds them. Current systems update the source and leave the inference graph dangling.

## Key Contribution

- **Definition of derived memories**: downstream conclusions whose validity or value depends on stored evidence — making "did the agent fix everything that depended on it?" a measurable property rather than an intuition.
- **DRM-bench**: 3,200 two-session scenarios for evaluating derived memory maintenance across **semantic, episodic, and procedural** memory types (session 1 establishes facts + derivations; session 2 changes the source and tests whether derivations were revised).
- **DUNE**: maps evidence to nodes and dependencies to edges, then propagates a source update through the resulting graph — the agent-memory analogue of incremental view maintenance.

## Technical Approach

The core structure is a dependency graph: each piece of evidence is a node, and an edge records that one memory was derived from another. When the user (or the world) changes a source fact, DUNE walks the edges outward from the changed node, flagging every dependent memory whose validity or value may have shifted, and revises them accordingly. This is deliberately database-shaped — materialized views exist for exactly this problem in SQL systems (a view over a table must be refreshed when the table changes), and the paper brings that discipline to agent memory stores.

## Results

On DRM-bench, among tested methods:

- **Source update accuracy**: 84.8% (best)
- **Derived update accuracy**: 73.6% (best)
- Improvements over baselines: averaged **F1 +9.6**, **LLM-Judge +14.8**, **SourceUpdate +22.2**, **DerivedUpdate +22.5** points

The derived-update gap (73.6% vs 84.8% on source) quantifies the paper's thesis: fixing the source fact is the easy part; propagating the fix through the inference graph is where systems still fail roughly a quarter of the time.

## Relevance to Our Domain

For anyone building persistent agent memory (the KB's agent-architecture topic already covers memory staleness and contradiction auditing), DUNE supplies the missing formalism: *update propagation*. Practical takeaways:

1. **Model derivations explicitly** — if your memory store keeps "user prefers X" alongside "plan built assuming X," you need the dependency edge or no update strategy can find the stale plan.
2. **Benchmark both levels separately** — source-update and derived-update accuracy diverge; a system that scores well on fact replacement can still be full of stale inferences.
3. **The database analogy is load-bearing** — incremental view maintenance (and its limits: when to recompute vs. incrementally patch, how deep the dependency chain goes) is a 40-year-old solved-in-principle problem whose tools transfer directly.

## Paper Metadata (verified 2026-12-03)

- **Canonical arXiv title**: "DUNE: Keeping Derived Memories Consistent with Changing Facts"
- **Authors**: Kexin Ma, Meng Zhang, Shenglin Chen, Changwu Zhang, Shixuan Liu, Ruochun Jin
- **Subjects**: cs.AI · Submitted 2 Dec 2026 (v1)

## References

- Paper: https://arxiv.org/abs/2612.03740
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.03740
