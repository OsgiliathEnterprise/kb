---
title: 'TimingAttack: Repair-Resilient Targeted Poisoning of Dynamic Graph-Based Agent
  Memory'
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: arXiv (2612.45072)
source_url: https://arxiv.org/abs/2612.45072
date: '2026-12-29'
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# TimingAttack: Repair-Resilient Targeted Poisoning of Dynamic Graph-Based Agent Memory

## Overview

TimingAttack studies how false information can persist in dynamic graph-based memory used by long-running agents. The attack combines implicit relationship-reasoning chains, rewriting of key supporting graph nodes, and text support triple units that reinforce the injected content. The authors argue that ordinary user injection is sufficient and that the attack can remain effective after memory updates and defenses.

## Problem Statement

Graph memory represents changing interactions as time-aware entity relations. If updates do not fully reconcile old and new evidence, an injected fact can retain supporting structure even after a repair or defense. This creates a memory-integrity problem: retrieving a graph node is not enough to establish that the fact is correct or current.

## Key Contribution

- Identifies a repair-resilient attack surface in dynamic graph memory.
- Combines relationship propagation, support-node rewriting, and reinforcing text units.
- Shows that ordinary user injection can carry the attack in the evaluated setting.
- Uses the attack to probe the completeness of memory update mechanisms.

## Technical Approach

The attack targets the relationships that make a memory entry appear supported. It propagates false information through implicit relation chains, weakens correct supporting nodes, and adds text support units that make the injection harder to remove. The paper evaluates the approach on Graphiti, a graph-memory framework, across six dataset and defense combinations.

## Results

TimingAttack achieved the highest post-defense attack success rate for each of the six evaluated dataset-defense combinations. It outperformed three comparable methods by up to 68.7% in relative terms. The abstract also presents the attack as a way to evaluate whether memory updates fully repair incorrect information.

## Relevance to Our Domain

This note is relevant to agent-memory security and defensive evaluation. It motivates testing whether updates and repairs actually remove supporting evidence, rather than merely changing the visible memory entry. The reported results are specific to the evaluated Graphiti configurations and should not be generalized without replication.

## References

- Paper: https://arxiv.org/abs/2612.45072
- DOI: https://doi.org/10.48550/arXiv.2612.45072
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.45072

## Grounding

Checked on 2026-12-29 against the arXiv abstract page and API record. This is an original synthesis based on the abstract; no full-text reproduction or independent result verification was attempted. Semantic Scholar returned HTTP 429, and targeted web_search and SearXNG queries returned no usable related-work results.
