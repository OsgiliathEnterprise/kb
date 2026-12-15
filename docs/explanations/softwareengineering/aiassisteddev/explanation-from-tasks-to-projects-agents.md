---
title: From Tasks to Projects — What Breaks When SWE-Agents Run Long-Horizon Software
  Engineering
diataxis: Explanation
domain: software-engineering
topic: ai-assisted-dev
source: arXiv
source_url: https://arxiv.org/abs/2612.21569
date: 2026-12-15
keywords:
- knowledge-base
- ai-assisted-dev
- software-engineering
- explanations
---
# From Tasks to Projects — What Breaks When SWE-Agents Run Long-Horizon Software Engineering

## Overview
Today's SWE-agents are evaluated and operated at *task* granularity: one repository snapshot, one issue, one patch. This position paper argues that the next frontier is **project-level engineering** — sustained work across many interdependent tasks on a live codebase over time — and identifies the three structural pillars an agent system needs to get there: persistent project-level memory, project-aware planning, and layered verification.

## Problem Statement
Single-issue benchmarks hide systemic failure modes that only appear over long horizons: agents forget decisions made in earlier tasks, re-derive context from scratch, sequence work in ways that create cross-task regressions, and verify each patch in isolation so that individually-correct changes compose into a broken project. Task-granularity agents have no mechanism for cross-task consistency.

## Key Contributions
- **Framing the shift** from task-level to project-level agentic SE, with an explicit definition of what a "project" adds: interdependent tasks, persistent state, and evolving acceptance criteria.
- **Three-pillar architecture** for project-level agents:
  1. **Agent-native infrastructure** — project-level memory that persists across tasks and lets later tasks inherit decisions, conventions, and prior failure knowledge rather than cold-starting.
  2. **Project-level planning** — decomposing a project into tasks while reasoning about *dependencies and ordering*, not just splitting work.
  3. **Project-level verification** — validation that goes beyond per-task tests to catch cross-task regressions and architectural drift.
- **Prototype + open challenges**: a working prototype exercising the pillars on real-world codebases, plus a candid discussion of remaining gaps.

## Technical Approach
The architecture layers memory beneath everything: each completed task writes distilled state (decisions, touched interfaces, known pitfalls) into a project store; the planner reads that store to order new tasks along dependency edges; and the verifier runs at two granularities — task-level (does this change do its job?) and project-level (does the whole still hold together after this change?). This turns the agent from a stateless patch-generator into a stateful contributor.

## Relevance to Our Domain
Directly informs how we operate coding-agent pipelines: per-task CI checks are necessary but insufficient for multi-task agent work. The memory → dependency-aware planning → dual-layer verification pattern is adoptable incrementally with existing tools (agent memory stores, task DAG runners, whole-project test gates) and is the missing middle layer between "agent fixes a bug" and "agent ships a feature epic".

## References
- Paper: https://arxiv.org/abs/2612.21569
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.21569
