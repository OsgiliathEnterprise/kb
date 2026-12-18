---
title: PluribusBench — Do LLM Agents Negotiate in Multi-Party Settings?
diataxis: Explanation
domain: ai-machine-learning
topic: multi-agent-systems
source: 'arXiv: PluribusBench (arXiv:2612.29306)'
source_url: https://arxiv.org/abs/2612.29306
date: 2026-12-18
keywords:
- knowledge-base
- multi-agent-systems
- ai-machine-learning
- explanations
---
# PluribusBench — Benchmarking LLM Negotiators Beyond Two Players

## Overview
PluribusBench is a benchmark for LLM agents in **three-party trade negotiations**, where two players compete over resources held by a third. It extends the two-player negotiation paradigm (Plautus-style games) into the multi-party regime and provides human baselines, a graded scoring scheme, and a fine-grained failure analysis of current frontier agents.

## Problem Statement
Existing negotiation benchmarks are almost exclusively two-player, but most real negotiations (procurement, cloud vendor deals, coalition building) involve three or more parties with shifting alliances. Two-player benchmarks miss coalitional dynamics entirely, so agent readiness for real negotiations is overestimated.

## Key Contribution
- Three-player trade negotiation environment with **560 human demonstrations and 1,350 annotated episodes** as reference data.
- Three-level grading: individual deal outcomes per pairwise match, per-round rankings, and final overall rankings — separating tactical skill from strategic positioning.
- Diagnostic taxonomy of failure modes, dominated by **social exclusion**: an agent is left out of profitable coalitions by the other two.

## Technical Approach
Agents negotiate over tradable resource bundles across repeated rounds; they may form and break coalitions. Human players provide baseline performance at the same tasks. Scoring decomposes each run into deal-level, round-level and session-level components, and the authors trace agent losses to specific strategic phases (who proposes coalitions, who is targeted).

## Results
- In two-player games, LLM agents reach or exceed human baselines.
- In three-player games, the same agents underperform humans, especially on social-strategic dimensions (alliance formation, exclusion avoidance).
- Failure is **strategically asymmetric**: performing well as the coalition *proposer* is much easier than performing well as the coalition *target*.
- Model scale is a poor predictor of negotiation skill — bigger is not reliably better.

## Relevance to Our Domain
For the KB's multi-agent-systems topic this is a cautionary benchmark: multi-agent frameworks evaluated in pairwise settings may be systematically unprepared for adversarial coalition dynamics. Scale-independence also weakens "use a bigger model" as a mitigation for agent negotiation failures.

## References
- Paper: https://arxiv.org/abs/2612.29306
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.29306
- Related: explanation-automated-weakness-amplification-agentic-red-teaming.md, explanation-negotiation-based-attacks-failure-mode.md
