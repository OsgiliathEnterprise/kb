---
title: 'Compose: Orchestrating Coding Agents for Large-Scale Multi-Repository Code
  Migrations'
diataxis: Explanation
domain: developer-tools-practices
topic: ai-coding-agents
source: 'arXiv: Compose: Orchestrating Coding Agents for Large-Scale Multi-Repository
  Code (arXiv:2612.06202)'
source_url: https://arxiv.org/abs/2612.06202
date: 2026-12-04
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- explanations
---
# Compose: Orchestrating Coding Agents for Large-Scale Multi-Repository Code Migrations

## Overview

Compose is an agentic system (from Microsoft) that centralizes the coordination of large-scale code migrations across many repositories. Instead of each owning team independently running a coding agent on its own codebase, a single contract derived from the user's instructions drives context-specific agents in every repository, and the system aggregates changes, validation evidence, and review feedback so the migration can be completed centrally rather than waiting on every team's schedule.

## Problem Statement

Code migrations (platform upgrades, dependency changes, architectural shifts) recur and are expensive in legacy code. The decentralized model — each team migrating its own repository — has two structural costs: teams repeat the same reasoning, implementation, and validation work, and the migration is only as fast as the slowest team's bandwidth. Coding agents already adapt edits to individual codebases, but the human directing the migration still must coordinate agent work across repositories and review the resulting changes one repo at a time.

## Key Contribution

- A centralized coordination layer for multi-repository migrations: a **contract** derived from user instructions records the migration goal and constraints; coding agents then make context-specific edits in each repository against that contract.
- **Cross-repository evidence aggregation**: Compose captures each repository's changes plus validation evidence, groups recurring edits into edit groups, and clusters related groups so review happens at the pattern level rather than per file.
- **Iterative, user-authorized feedback loop**: review feedback is carried into later iterations, which proceed only with user authorization.

## Technical Approach

The architecture separates three concerns: (1) a migration contract that encodes intent and constraints once; (2) per-repository coding agents that adapt the contract to local code context; (3) a coordination plane that clusters recurring edits across repositories for review and feeds accepted/rejected feedback back into subsequent agent iterations. The clustering step is what makes large migrations tractable: instead of reviewing thousands of individual diffs, reviewers see groups of semantically related edits.

## Results

- **Ten historical open-source migrations**: six met all core requirements in the first iteration; review feedback completed the remaining four.
- **Parser SDK migration at Microsoft (350 repositories)**: 285 repositories passed build and corpus regression checks in the first iteration; two further iterations completed the migration. The 4,036 edit occurrences collapsed into just 11 edit groups — strong evidence that recurring edits cluster tightly, which is what makes centralized review feasible at this scale.

## Relevance to Our Domain

This extends the coding-agent literature from single-repository task solving (SWE-bench-style) to **fleet-scale orchestration**: the unit of work becomes a cross-repository program with a shared contract, validation evidence, and clustered review. It complements notes on multi-agent orchestration and agent harness design — the "harness" here is the coordination plane that turns N independent agents into one accountable migration. The 4,036 → 11 edit-group compression ratio is a useful quantitative anchor for designing any system that must aggregate agent output at portfolio scale.

## References

- Paper: https://arxiv.org/abs/2612.06202
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.06202
