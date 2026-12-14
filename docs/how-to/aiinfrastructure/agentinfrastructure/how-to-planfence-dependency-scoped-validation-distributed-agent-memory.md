---
title: 'PlanFence: Dependency-Scoped Validation for Distributed LLM-Agent Memory'
diataxis: How-to Guide
domain: ai-infrastructure
topic: agent-infrastructure
source: arXiv
source_url: https://arxiv.org/abs/2609.03340
date: 2026-09-03
keywords:
- knowledge-base
- agent-infrastructure
- ai-infrastructure
- how-to
---
# PlanFence: Dependency-Scoped Validation for Distributed LLM-Agent Memory

## Overview

Distributed LLM-agent teams can read the latest shared facts and still act on an obsolete plan. The paper names this failure mode **stale-plan execution**: a planner derives an action from requirement r₃, another agent commits r₄, and an executor receives r₄ without ever replacing the plan derived from r₃ — state freshness does *not* imply plan validity. PlanFence is a dependency-scoped action-validation protocol: plans cite the exact public records they were built from, and before executing any external action the executor validates only those cited records that can actually affect it — replanning once or blocking when validation is incomplete.

## Problem Statement

- Freshness-only designs (read latest state, act) fail silently: in 30 controlled live workflows with a post-plan revision, a freshness-only executor acted on the obsolete plan **in every task**
- Full-state revalidation is wasteful: validating all shared records before each action scales badly as the keyspace grows and forces repeated update-path coordination as churn grows
- The gap between "the data changed" and "my plan is invalid" is unaddressed by existing agent-memory designs

## Key Contribution

- **Stale-plan execution** defined as a first-class failure mode distinct from stale *data*
- **PlanFence protocol**: plans carry explicit citations of the public records they used; validation is scoped to the dependency set that can affect the pending external action
- **Bounded recovery policy**: on incomplete validation, replan once or block — never act on an unvalidated plan
- **Two conditional boundaries** (controlled replay): proactive synchronization wins at low churn (lower coordination stall); PlanFence wins as churn grows (no repeated update-path coordination) and as the shared keyspace grows (no validating unrelated state)

## Technical Approach

1. **Cite dependencies**: when a planner produces a plan, record exactly which public records it read
2. **Scope validation at execution time**: before an external action, check only cited records that can affect *that* action — not the whole keyspace
3. **Replan-once-or-block**: if any dependency is invalid or unverifiable, replan once; still incomplete → block rather than act
4. **Choose sync strategy by regime**: low-churn workloads → proactive synchronization (less stall); high-churn or large-keyspace workloads → PlanFence's lazy scoped validation

## Results

- 30 controlled live workflows with a post-plan revision: freshness-only executor fails on every task; PlanFence completes all tasks without an invalid action
- Controlled replay shows the crossover: proactive sync is cheaper at low churn, PlanFence dominates as churn and keyspace size grow
- The authors are explicit these are *safety and systems-cost* results under controlled conditions — not general task-accuracy gains

## Relevance to Our Domain

- **Citations make plans auditable**: the same pattern applies to any multi-agent pipeline where downstream agents consume upstream decisions — record what each decision was based on, and you can cheaply detect when it's no longer valid
- **Scoped validation beats both extremes**: neither "trust freshness" nor "revalidate everything" is right; dependency scoping gives O(affected records) cost instead of O(keyspace)
- **Replan-once-or-block** is a practical guardrail for production agent teams: the failure mode (acting on an obsolete plan) is worse than the cost (one extra replan or a blocked action)
- Complements our AgentChaos note: PlanFence addresses *correctness under concurrent mutation*, AgentChaos addresses *robustness to injected faults* — together they cover two axes of agent-system reliability

## References

- Paper: https://arxiv.org/abs/2609.03340
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2609.03340
- Related work: Multi-Agent Memory from a Computer Architecture Perspective (arXiv:2603.10062)
