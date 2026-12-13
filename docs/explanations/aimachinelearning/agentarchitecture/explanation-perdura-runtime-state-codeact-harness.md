---
title: 'Perdura: The Model Decides, the Runtime Keeps State'
diataxis: Explanation
domain: ai-machine-learning
topic: agent-architecture
source: 'arXiv: Perdura: The Model Decides, the Runtime Keeps State (arXiv:2612.05288)'
source_url: https://arxiv.org/abs/2612.05288
date: 2026-12-05
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- explanations
---
# Perdura: The Model Decides, the Runtime Keeps State

## Overview
As LLMs grow stronger, how much should the agent harness still do? This paper argues for a clean division of labor: *the model decides, and the harness keeps the state of the task*. When actions are code (CodeAct-style), the state an agent creates is precisely the state of a running program — so the runtime, not the model, should own it. Perdura is a CodeAct harness built on that principle: its runtime maintains task state and shows the model a projection of it instead of a raw transcript.

## Problem Statement
Today's harnesses keep a transcript — a record of what happened — and leave the model to re-derive at every step what currently holds. That forces the model to spend tokens re-establishing state that an execution environment already knows for certain, inflating cost and creating fragility: with no authoritative state store, a crashed runtime cannot resume mid-task.

## Key Contribution
- A division-of-labor principle for harness design: the model decides; the runtime keeps state — argued to hold for any task whose actions are code.
- Perdura: a CodeAct harness whose runtime tracks program state and presents the model a projection of it.
- Empirical result: against four widely used harnesses, Perdura lies on the score-cost Pareto frontier in seven of eight model-benchmark settings.
- Demonstrated value of the state mechanisms: without them, a strong model holds its score within run-to-run variation but at 11–38% higher cost; and a runtime killed mid-task resumes from its stored state.

## Technical Approach
The harness executes agent actions as code inside a persistent runtime. The runtime records the resulting program state (variables, side effects, running processes) and feeds the model a compact projection of that state rather than replaying history. The model never has to "recompute" what happened — it reads current state and decides the next action. This makes stored program state double as a crash-recovery checkpoint.

## Results
- Pareto frontier in 7/8 settings versus four widely used harnesses.
- Ablation: removing the state mechanisms keeps scores within run-to-run variation but raises cost by 11–38%.
- Crash resilience: after a runtime kill mid-task, execution resumes from stored state.

## Relevance to Our Domain
Directly relevant to our agent-harness design notes (Anatomy of an Agent Harness, EvoX harness-as-runtime-policy, AutoCompact). The paper gives a concrete, testable criterion for where state should live in an agent stack: if actions are code, the runtime is the authoritative source of truth and the model consumes projections. This aligns with durable-execution patterns in our coverage — stored program state doubles as a checkpoint, so harness design and crash recovery become the same mechanism.

## References
- Paper: https://arxiv.org/abs/2612.05288
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.05288
