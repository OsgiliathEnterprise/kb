---
title: 'SWE-Gate: Review-Constraint Compliance in Repository-Level Coding Agents'
diataxis: Explanation
domain: software-engineering
topic: ai-assisted-dev
source: arXiv
source_url: https://arxiv.org/abs/2609.04167
date: 2026-09-03
keywords:
- knowledge-base
- ai-assisted-dev
- software-engineering
- explanations
---
# SWE-Gate: Review-Constraint Compliance in Repository-Level Coding Agents

## Overview

Repository-level SWE benchmarks measure whether generated patches pass functional tests — but real-world patch acceptance is also gated by **review constraints** derived from human review comments (naming conventions, architectural boundaries, "don't touch this file", etc.). SWE-Gate is a repository-level benchmark that evaluates *both* functional correctness and review-constraint compliance as separate axes. Across 303 repair instances in 75 open-source Python repositories, four LLM backends under a common agent scaffold show a substantial gap: of **644 repairs that pass the functional tests, 221 (≈34%) fail to satisfy the provided review constraints**.

## Problem Statement

- Functional-test-only evaluation overestimates real-world patch acceptability
- Review-derived acceptance constraints are systematically ignored by existing benchmarks even though they determine whether a human reviewer merges the patch
- No prior benchmark separates *issue-resolution capability* from *review-constraint compliance* as measurable, independent axes

## Key Contribution

- **Constraint extraction pipeline**: review constraints mined from real PR review comments; repository-level repair instances synthesized around them
- **Dual test suites per instance**: separate functional tests and constraint tests, plus non-compliant and gold patches — enabling explicit separation of the two capability axes
- **Scale**: 303 repository-level repair instances across 75 open-source Python repositories spanning diverse software domains
- **Replication package** (code, data, results) publicly available

## Technical Approach / Benchmark Structure

1. Mine review constraints from real PR review comments in target repositories
2. Synthesize repair instances where the fix must satisfy both functional tests and extracted constraints
3. Ship per instance: functional test suite + constraint test suite + a non-compliant patch (fails constraints) + a gold patch (passes both)
4. Evaluate agents under a common scaffold; report functional success, constraint compliance, and their intersection

## Results / Key Numbers

- 303 instances, 75 Python repositories, diverse domains
- Four LLM backends spanning capability levels, one shared coding-agent scaffold
- **644 functionally-passing repairs → 221 fail review constraints (≈34% gap)**
- Conclusion: functional-only evaluation materially overestimates agents' ability to satisfy the full repair specification

## Relevance to Our Domain

- **The 34% gap is a planning number**: if you deploy coding agents against real repositories, expect roughly one in three "green" patches to be rejected on review grounds — budget for human review or constraint-aware prompting accordingly
- **Constraint tests as CI gates**: the dual-suite design (functional + constraint) is directly portable — encode your team's review conventions as executable checks and run them alongside functional tests in agent pipelines
- **Complements our MM-IssueLoc reference note** (issue-localization evaluation): SWE-Gate covers the *repair* stage, MM-IssueLoc the *localization* stage — together they bracket repository-level agent evaluation
- Related: SWE-PRBench (code-review quality vs PR history) attacks the same gap from the review side

## References

- Paper: https://arxiv.org/abs/2609.04167
- Replication package: https://github.com/DeepSoftwareAnalytics/SWE-Gate
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2609.04167
- Related work: SWE-bench (swebench.ai), SWE-PRBench (arXiv:2603.26130)
