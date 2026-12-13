---
title: 'Rethinking Agent Skill Orchestration: Do we Need to Compile Skills Before
  Each Execution?'
diataxis: Explanation
domain: ai-infrastructure
topic: agent-infrastructure
source: 'arXiv: Rethinking Agent Skill Orchestration: Do we Need to Compile Skills
  Before (arXiv:2612.07398)'
source_url: https://arxiv.org/abs/2612.07398
date: 2026-12-07
keywords:
- knowledge-base
- agent-infrastructure
- ai-infrastructure
- explanations
---
# Rethinking Agent Skill Orchestration: Do we Need to Compile Skills Before Each Execution?

## Overview
The standard recipe for agent-skill systems is: retrieve relevant skills per task, orchestrate them on the fly. This paper (SkillRSI) challenges the "on the fly" half. Observing that successful executions of the *same task type* follow a highly consistent skill composition, the authors compile that composition **once, at induction time**, into a reusable "prefab" — collapsing per-execution orchestration into a cheap select-and-fill operation, and turning the compile step itself into a self-improvement loop.

## Problem Statement
Per-instance skill orchestration wastes resources and memory: every new task triggers fresh LLM calls to re-compose essentially the same skill graph, adding latency and discarding the composition knowledge accumulated in earlier executions. Prior work compiled skills into dependency graphs or induced reusable skills offline, but still left the actual orchestration to test time, redone for every task.

## Key Contribution
- **SkillRSI**: compiles an agent's skill-guided trajectories into **one prefab per task type**, where a prefab pairs:
  1. a **slotted, task-level procedure** (the stable skeleton of how to solve the task type, with parameter slots), and
  2. **rules verified against the trajectories** (guardrails/constraints validated on the recorded successes).
- At test time the agent only **selects the matching prefab and fills its slots** — no re-composition, no extra orchestration LLM calls.
- **Recursive self-improvement without touching the backbone**: recompiling prefab-guided trajectories feeds back into better prefabs; the base model is never updated.
- **Cross-model distillation for free**: prefabs compiled by a stronger model can be used directly by a smaller model — the amortized skill composition transfers across models.

## Technical Approach
Induction phase: collect successful skill-guided trajectories for a task type → detect the consistent composition → emit a prefab (procedure template + verified rules). Execution phase: task-type matching → prefab selection → slot filling → execute. Improvement phase: trajectories produced under prefab guidance are mined to recompile improved prefabs (the "RSI" loop). Evaluation uses DeepSeek-V3.2 as the backbone.

## Results
On **ALFWorld, ScienceWorld, WebShop and MedCalc-Bench**, SkillRSI outperforms existing methods in **all evaluation settings** with DeepSeek-V3.2, while taking **fewer interaction steps** than the strongest baseline. Prefab reuse by a smaller model demonstrates cross-model distillation.

## Relevance to Our Domain
- Direct input to the KB's agent-skill architecture discussions (see [[explanation-scode-verified-experience-shared-skills]]): compiled prefabs are the "amortized planning" counterpart to per-query skill retrieval — a concrete design choice with measurable latency/step savings.
- The prefab-as-distillation-artifact idea (strong model → procedural artifact → weak model) is a cheap alternative to fine-tuning for production agent fleets; pairs naturally with LoRA-based consolidation approaches.
- The recompile-from-trajectories feedback loop is a reusable pattern for any skill library we operate.

## References
- Paper: https://arxiv.org/abs/2612.07398 (v1, submitted 2026-12-04; 29 pages, 11 figures)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.07398?fields=citationCount,year
- Related in vault: [[explanation-scode-verified-experience-shared-skills]], [[explanation-evofoundry-experience-to-lora]]
