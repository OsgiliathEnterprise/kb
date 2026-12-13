---
title: 'ReviewBench-M: Evaluating Repository-Level Maintainability Agents from Real
  Code Reviews'
diataxis: Explanation
domain: developer-tools-practices
topic: ai-coding-agents
source: 'arXiv: ReviewBench-M: Evaluating Repository-Level Maintainability Agents
  from Real (arXiv:2612.07307)'
source_url: https://arxiv.org/abs/2612.07307
date: 2026-12-04
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- explanations
---
# ReviewBench-M: Evaluating Repository-Level Maintainability Agents from Real Code Reviews

## Overview

ReviewBench-M is a benchmark for coding agents that must respond to **real human code-review requests by editing the code itself**. Its distinguishing property: passing existing tests is necessary but **nowhere near sufficient** — about half of test-passing patches are rejected on maintainability grounds, and even frontier models pass full review only ~70 % of the time.

## Benchmark Specification

| Dimension | Value |
|---|---|
| Tasks | **100** review-driven repository-level maintainability tasks |
| Source | **91** real GitHub repositories, drawn from 213 curated projects via LLM screening + manual review |
| Languages | **13** |
| Isolation | **7 offline Docker lanes** |
| Maintainability dimensions | modularity, API design, duplication, complexity, testability, readability |
| Evaluation runs | **13 models × 100 tasks = 1,300 runs** |

**Task setup**: each task pairs a repository snapshot with a human-maintainer review request; the agent edits code inside an offline container and **cannot later pull the Git history** (so it cannot copy the real fix).

**Scoring protocol** (per task):
1. Gate: the patch must **compile and pass all existing tests**.
2. Maintainability: **three LLM judges from different model families**, given the downstream callers and the human-merged fix; only **completeness** is judged — alternative designs that fix the problem are accepted.
3. Objective reinforcement: static **complexity and duplication checks** back up the judges' decisions.

## Headline Numbers

- **90.1 %** of patches from all 13 models compile and pass tests.
- **51.9 %** of test-passing patches are **rejected** by the judges — failures are *incomplete migrations, thin wrappers, and silent bugs on untested paths*.
- Only **43.3 %** of patches win **unanimous** approval from all three judges (cross-family judging agreement is itself imperfect).
- Top scores: **Claude Fable 5.2 at 72 %**, **GPT-6.1 Terra at 71 %**; open models trail (best: Kimi-K3 at 40 %).
- The "tests green ≠ good code" gap is stark: some models keep tests green on **over 95 %** of tasks yet reach maintainability scores as low as **26 %**.

## When to Use

- Evaluating whether a coding agent can do **review follow-up work** (not just first-pass patches) on real repositories.
- Calibrating expectations: benchmark scores here measure *maintainability*, not compilability — always check both tiers.
- As a template for internal benchmarks: the gate-then-judge-then-static-check protocol (three judges from different model families, completeness-only judging, downstream callers provided) is a reusable design.

## Related

- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.07307?fields=title,citationCount,year

## References

- Paper: https://arxiv.org/abs/2612.07307
