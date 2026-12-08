---
title: 'When Knowledge Goes Stale: Evaluating and Repairing Externalized Knowledge
  in GUI Agents under Environment Drift'
diataxis: Explanation
domain: ai-machine-learning
topic: agent-architecture
source: arXiv
source_url: https://arxiv.org/abs/2612.11614
date: 2026-12-07
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- explanations
---
# When Knowledge Goes Stale: Evaluating and Repairing Externalized Knowledge in GUI Agents under Environment Drift

## Overview
WebArena-Drift is a controlled diagnostic benchmark for a specific weakness of memory-augmented GUI/web agents: knowledge distilled from past trajectories becomes **stale and actively misleading** when the environment's UI or workflows change. The paper pairs the benchmark with **MemoryRepair**, a targeted maintenance procedure, and answers three questions: does drift stale the memories, does that hurt agents, and can targeted repair recover the utility.

## Benchmark Specification (lookup)
| Property | Value |
|---|---|
| Base environment | WebArena-style web tasks |
| Drift mechanism | Controlled changes to UI elements and workflow transitions |
| Feasibility guarantee | Tasks remain solvable after drift (drift ≠ impossible) |
| Evaluated axes | (1) staleness of pre-drift memories; (2) utility of memories for GUI agents post-drift; (3) effectiveness of memory repair |
| Key measured staleness | ~**25%** of pre-drift memory entries judged stale after drift |
| Key measured effect | Memory-driven performance gains **decline** after drift |

## MemoryRepair Procedure (as evaluated)
1. Identify memory entries **implicated in failed executions** (not all memories — targeted, not wholesale).
2. **Re-explore the source tasks** of those implicated memories to regenerate correct knowledge from the current environment.
3. Apply updates **to subsequent tasks** (repair affects future rollouts, not the failed one).

Reported effect: MemoryRepair reduces the proportion of stale entries and yields **greater post-drift task-success gains than unrepaired memories**.

## Design Rationale
Uncontrolled environment change is the natural enemy of trajectory-reuse memory: the agent cannot tell "my memory is wrong" from "I executed it badly". WebArena-Drift isolates this by mutating interfaces/workflows while preserving task feasibility, so any success drop attributable to memory content is attributable to staleness.

## Relevance to Our Domain
The evaluation companion to our agent-memory notes (E2Mem, Leto, contradiction-judge auditors, route-to-remember): it supplies hard numbers (≈25% staleness post-drift) and, more importantly, an actionable stance — **memory validation and maintenance must be budgeted alongside memory accumulation**. Use WebArena-Drift's drift-preservation design (change UI, keep feasibility) as the template when designing regression suites for our own long-running agents.

## References
- Paper: https://arxiv.org/abs/2612.11614
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.11614
