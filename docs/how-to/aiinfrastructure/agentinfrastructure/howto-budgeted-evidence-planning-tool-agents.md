---
title: 'Decision Certificates Without a Shared Snapshot: Budgeted Evidence Planning
  for Tool-Using Agents'
diataxis: How-to Guide
domain: ai-infrastructure
topic: agent-infrastructure
source: 'arXiv: Decision Certificates Without a Shared Snapshot: Budgeted Evidence
  Planning for Tool-Using Agents (arXiv:2612.31172)'
source_url: https://arxiv.org/abs/2612.31172
date: 2026-12-22
keywords:
- knowledge-base
- agent-infrastructure
- ai-infrastructure
- how-to
---
# Decision Certificates Without a Shared Snapshot: Budgeted Evidence Planning for Tool-Using Agents

**Authors:** K. Bhargavi , Muralidhar Kurni

## Overview

Tool-using agents often make decisions after reading independent systems at different times. When those systems expose only aggregates, the agent must choose which additional counts to request and decide when the evidence is insufficient for a verdict. This paper introduces a **certificate for threshold rules over a matched roster**, together with an evidence planner that operates under a fixed observation budget. The approach is designed to preserve independently checkable decisions without requiring a shared snapshot.

## Problem Statement

- Independent sources can change between observations, so aggregates may not describe the same point in time.
- Requesting every available group count is expensive and may exceed the observation budget.
- An agent needs a principled stopping rule: continue refining evidence or abstain when the threshold cannot be settled.

## Key Contribution

- A **decision certificate** for threshold rules over a matched roster.
- An **evidence planner with a fixed observation budget**.
- **Two local revision fences** that bound the observation window at each source.
- A dynamic program that computes the strongest bounds a verifier could obtain by optimistically refining selected group counts.
- A stopping rule that permits abstention without losing a verdict the interval verifier could issue within budget.

## Technical Approach

1. Express the decision as a threshold rule over a matched roster.
2. Record source-wide and requested group receipts in a certificate rather than assuming a common snapshot.
3. Bound each source's observation window with local revision fences.
4. Use the dynamic program to estimate optimistic verifier bounds for selected group-count refinements.
5. Keep observing while the bounds can settle the threshold; otherwise stop and abstain when required. The full text describes a polynomial-time reachability calculation that can supply a sound stopping reason even before remaining intervals are refined.

The paper also releases the planner, replay fixtures and verifiers, including controlled PostgreSQL and SQLite fixtures for independent checks of two decisions.

## Results

- The full text evaluates **six sequential sensing policies and a hindsight ceiling** over the 6,435 scenarios, and checks the planner against exhaustive search.
- Across **6,435 procurement and county replay scenarios**, adding the stopping rule to a greedy observation policy preserved its verdict on every task.
- At a budget of **four**, additional group requests decreased by **26.8% in procurement** and **37.9% in the county replay**.
- Every issued verdict agreed with the reference.

## Relevance to Our Domain

This is relevant to agent runtimes and database-backed tools where evidence arrives from independent, mutable sources. The important pattern is to make the observation budget and revision window explicit, and to use verifier bounds to decide when further evidence collection is worthwhile.

## References

- Paper: https://arxiv.org/abs/2612.31172
- Full text: https://arxiv.org/html/2612.31172v1
- PDF: https://arxiv.org/pdf/2612.31172
- DOI: https://doi.org/10.48550/arXiv.2612.31172 — subjects cs.AI and cs.DB.
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.31172
