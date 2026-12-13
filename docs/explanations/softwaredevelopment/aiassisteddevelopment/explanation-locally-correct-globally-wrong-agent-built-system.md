---
title: 'Locally Correct, Globally Wrong: The Defects Humans Had to Catch in an Agent-Built
  System'
diataxis: Explanation
domain: software-development
topic: ai-assisted-development
source: 'arXiv: Locally Correct, Globally Wrong: The Defects Humans Had to Catch in
  an Agent-Built (arXiv:2612.04234)'
source_url: https://arxiv.org/abs/2612.04234
date: 2026-12-03
keywords:
- knowledge-base
- ai-assisted-development
- software-development
- explanations
---
# Locally Correct, Globally Wrong: The Defects Humans Had to Catch in an Agent-Built System

## Overview
Coding agents can produce code that passes every automated test and still ships defects that humans later find. This study (Lee, Dai, Wijaya, Li — APSEC 2026 poster) measures exactly that gap on a *deployed* system: it traces agent-written code forward to the human-directed corrections that followed, using a blame-linkage procedure, and classifies what the tests missed. The headline: **95 defects across 57 agent commits**, many of which fall *outside* the established function-level error taxonomy — dominated by inconsistent sources of truth and incomplete change propagation — and only a minority were caught by automated tests at all.

## Problem Statement
Agent output is usually assessed with unit/integration tests, which measure local functional correctness. But in real systems, defects often live *between* functions: two modules disagreeing about which value is authoritative, or a change applied in one place but not propagated to its dependents. These are invisible to function-scoped tests and, the authors show, also invisible to existing defect taxonomies that were built around human-written code.

## Key Contribution
- A **blame-linkage procedure** connecting agent commits to subsequent human corrections, turning real post-merge fixes into a labeled defect dataset for agent-built code.
- An empirical corpus of **95 defects in 57 agent commits** from a deployed system.
- A taxonomy comparison against Tambon et al.'s function-level error taxonomy: many agent defects don't fit it — the novel clusters are **inconsistent sources of truth** and **incomplete change propagation**.
- An initial public dataset for benchmarking defect detection on agent-written code, using human-directed corrections as ground truth.

## Technical Approach
The method is longitudinal rather than snapshot-based: instead of asking "is this commit correct?", the authors ask "what did a human later have to fix in code an agent wrote?" Each human correction is linked back (via blame) to the originating agent commit, and the pair is classified. Testing coverage of each defect is then checked against the repository's automated test suite to measure how much the safety net actually caught.

## Results
- 95 defects identified across 57 agent commits in a deployed system.
- A large share of defects fell **outside** the function-level error taxonomy — cross-module consistency failures (source-of-truth conflicts, unpropagated changes) are the dominant novel category.
- Only a **minority** of defects were caught by automated tests; most required human review or post-deployment feedback.

## Relevance to Our Domain
This is direct evidence for our "passing checks ≠ completion" thread: test gates on agent PRs systematically under-cover the defect classes agents actually produce, and those classes are *structural* (consistency across the codebase) rather than *local* (wrong logic in one function). Practical implications for our review pipeline: (1) add cross-module consistency checks — "does this change touch every site that reads X?" — to agent-PR review; (2) treat human post-merge corrections as a free, high-signal training/evaluation dataset for agent defect detection. Related: [[explanation-evidence-interpretation-coding-agents]], [[explanation-comprehension-gap-llm-assisted-development]], [[reference-swe-gate-review-constraint-compliance]].

## References
- Paper: https://arxiv.org/abs/2612.04234 (Lee, Dai, Wijaya, Li — 3 pages, APSEC 2026 Poster Track)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.04234
