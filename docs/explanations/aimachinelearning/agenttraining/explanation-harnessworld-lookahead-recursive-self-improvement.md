---
title: 'HarnessWorld: Learning to Look Ahead for Efficient Recursive Self-Improvement
  of Agent Harnesses'
diataxis: Explanation
domain: ai-machine-learning
topic: agent-training
source: 'arXiv: HarnessWorld: Learning to Look Ahead for Efficient Recursive Self-Improvement
  (arXiv:2612.15249)'
source_url: https://arxiv.org/abs/2612.15249
date: 2026-12-10
keywords:
- knowledge-base
- agent-training
- ai-machine-learning
- explanations
---
# HarnessWorld: Learning to Look Ahead for Efficient Recursive Self-Improvement of Agent Harnesses

## Overview
Yu, Chen, Yang, Lu & Chen (arXiv:2612.15249, submitted 2026-12-09) tackle the cost bottleneck of **recursive self-improvement of agent harnesses**: agents revising the software that governs how they act. Testing candidate harness edits requires repeated model calls and environment interactions; HarnessWorld learns a world model over harness edits to predict their effects *before* executing them.

## Problem
In self-improving agent loops, every candidate edit to the harness must be evaluated on tasks, which is expensive. A world model could pre-screen edits, but two obstacles remain: (1) **one-step scores undervalue edits that enable later gains** (a bad-looking edit may unlock a good follow-up), and (2) a **fixed world model drifts** as the state and edit distributions shift during the search.

## Key Contribution
- Models **harness edits as state transitions** and jointly predicts agent behavior and task performance.
- **Multi-step lookahead**: proposes follow-up edits from predicted successor states and ranks entire edit *paths* by a weighted average of predicted task scores — so enabling edits are not pruned by myopic scoring.
- **Selective real evaluation**: only the first edit of the highest-scoring predicted path is actually executed on real tasks.
- **Online world-model updates** from observed transitions of both accepted and rejected edits, countering distribution drift.

## Results
Against exhaustive evaluation, HarnessWorld achieves **higher overall Task Goal Completion on AppWorld** and a **higher overall Mean Final Score on ScienceWorld**, while cutting scored task executions by **over 60%** on each benchmark and end-to-end GPU hours by **44.2% (AppWorld)** and **42.9% (ScienceWorld)**. It is thus both cheaper *and* better than brute-force evaluation — the lookahead search finds better edit sequences than greedy testing.

## Relevance to Our Domain
Directly applicable to our self-improving harness work (cf. existing notes on MODHarness-RL, MiniRSI, experience-handoff RSI): the pattern "learn a transition model of your own configuration space, search paths offline, spend real compute only on the winning first step" is a general recipe for making agentic auto-research affordable. The online-update loop is the key discipline when the edit distribution moves under search.

## References
- Paper: https://arxiv.org/abs/2612.15249
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.15249
