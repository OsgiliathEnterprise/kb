---
title: 'GSE: Learning Globally Reusable Skills for Coding Agents'
diataxis: How-to Guide
domain: software-engineering
topic: ai-assisted-dev
source: arXiv
source_url: https://arxiv.org/abs/2608.06153
date: 2026-08-06
keywords:
- knowledge-base
- ai-assisted-dev
- software-engineering
- how-to
---
# GSE: Learning Globally Reusable Skills for Coding Agents

## Overview

Coding agents can improve without retraining by accumulating *skills* — reusable procedures and knowledge units they load on demand. But existing skill-evolution approaches treat evolution as a stream of *local* updates: each new skill is added without regard to how it relates to existing skills, producing overfitted, task-specific updates that don't generalize. GSE (Globalized Skill Evolution) instead jointly optimizes **skill compatibility** (consistency across the skill bank) and **skill generalization** (reuse across tasks) using three mechanisms: a Skill Relation Graph that models inter-skill relationships, cluster-based skill consolidation that abstracts reusable capabilities from local updates, and replay-driven verification that guards against overfitting and behavioral regression. Evaluated on two SWE tasks with two state-of-the-art coding agents (OpenHands and mini-SWE-agent), GSE consistently achieves the best precision, recall, and F1.

## Problem Statement

- Local skill evolution ignores relationships among skills, producing an incoherent, redundant skill bank
- Locally-optimized skill updates overfit to the task that produced them and fail to transfer to new tasks
- Naive accumulation risks behavioral regression — a "useful" new skill can degrade behavior on previously-handled cases
- No mechanism existed to jointly optimize skill compatibility and generalization

## Key Contribution

- **Skill Relation Graph (SRG)**: an explicit graph over the skill bank modeling relationships; skills co-evolve with their relations, keeping the bank consistent rather than append-only
- **Cluster-based skill consolidation**: groups related local updates into abstracted, reusable capabilities — the mechanism by which local experience becomes global reuse
- **Replay-driven verification**: before a skill update is accepted, replay existing tasks to detect overfitting and behavioral regressions
- **Strong empirical results**: best precision/recall/F1 on bug-revealing test generation and false-positive bug-report filtering across OpenHands and mini-SWE-agent; +6.1–34.1% precision and +31.8–180.0% recall on test generation vs. existing evolution techniques; +15.4–96.4% precision and +13.1–19.8% recall on filtering; +61.4% F1 on an internal industrial agent deployment

## Technical Approach

1. **Collect local skill updates** from agent experience (as in prior skill-evolution methods)
2. **Maintain the SRG**: represent each skill and its relationships to other skills; update the graph as skills evolve so the bank stays coherent
3. **Consolidate by clustering**: cluster related local updates and abstract each cluster into a reusable capability — this is where "local" becomes "globally reusable"
4. **Verify by replay**: run a replay set of previously-solved tasks against the candidate skill bank; reject updates that regress behavior
5. **Deploy**: the verified skill bank is used by the coding agent for new tasks; the loop repeats

## Results

| Task | Agent | GSE vs. existing evolution methods |
|------|-------|-----------------------------------|
| Bug-revealing test generation | OpenHands / mini-SWE-agent | +6.1–34.1% precision, +31.8–180.0% recall |
| False-positive bug-report filtering | OpenHands / mini-SWE-agent | +15.4–96.4% precision, +13.1–19.8% recall |
| Internal industrial agent deployment | — | +61.4% F1 |

GSE consistently achieves the best precision, recall, and F1 across both agents on both tasks.

## Relevance to Our Domain

This paper formalizes what agent-framework teams are doing ad hoc: a *skill bank without relation modeling and regression gating is a liability, not an asset*. Practical takeaways for coding-agent operations:

- **Model skill relations explicitly** — an append-only skill store degrades; a graph with co-evolution keeps skills coherent
- **Consolidate before you accumulate** — clustering local updates into abstract capabilities is what makes skills reusable across projects rather than task-specific patches
- **Gate skill changes with replay** — treating the skill bank like code (replay = regression test suite) prevents the "new skill fixes one bug, breaks three others" failure mode
- **The recall gains are the headline** — up to 180% recall on bug-revealing test generation suggests consolidated skills surface failure patterns that per-task skills miss entirely

## References

- Paper: https://arxiv.org/abs/2608.06153
- PDF: https://arxiv.org/pdf/2608.06153
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2608.06153
