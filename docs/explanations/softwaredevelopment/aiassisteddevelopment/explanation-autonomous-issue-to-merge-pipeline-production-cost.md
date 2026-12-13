---
title: 'Measuring an Autonomous Issue-to-Merge Pipeline in Production: Cost, Autonomy,
  and What the Instrumentation Missed'
diataxis: Explanation
domain: software-development
topic: ai-assisted-development
source: 'arXiv: Measuring an Autonomous Issue-to-Merge Pipeline in Production: Cost,
  Autonomy, (arXiv:2612.01448)'
source_url: https://arxiv.org/abs/2612.01448
date: 2026-12-02
keywords:
- knowledge-base
- ai-assisted-development
- software-development
- explanations
---
# Measuring an Autonomous Issue-to-Merge Pipeline in Production: Cost, Autonomy, and What the Instrumentation Missed

## Overview

Most published cost figures for agentic software engineering come from benchmarks — tasks with a known-good patch, no reviewer, and no users. This paper is one of the few *production* measurements: an autonomous issue-to-merge pipeline running against a live research data management application over five months, triggered by a human applying a single issue label.

## Problem Statement

Benchmark-derived cost numbers systematically understate real operation because they omit review, iteration on feedback, and the long tail of non-benchmark work. The study asks what an actually-deployed pipeline costs, how autonomous it truly is, and what measurement infrastructure survives contact with production.

## Key Findings (Reference Numbers)

**Cost** — reported on two bases because part of the history was only estimable:
- $961.24 billed per API key (measured), plus $256.80 for an earlier period available only as an estimate.

**Autonomy** — measured as "did a person have to commit before the change could merge?", recovered from pre-squash histories that squash-on-merge had destroyed:
- **67.9%** of merged agent-authored requests needed no human commit at all.
- **Escalation predicts intervention**: 76.0% of escalated requests needed a human commit, versus 12.5% of non-escalated ones.

**Cost structure** — generation is the minority of the bill:
- Implementation accounts for only **31.0%** of the cost attributable to agent-authored requests.
- Review costs **0.935–1.601×** implementation once the cost of reviewing human-authored work is removed.

**Per-change framing and regime detail** (from the paper's contribution list):
- The deployment spans **151 days** against a production codebase with real reviewers and real users, at **single-digit to low double-digit dollars per merged change**, inclusive of review, testing, and documentation.
- Of the five-month window, roughly three months carried autonomous production: the pipeline did not exist in the first month, and autonomous implementation stopped in the last while review and documentation agents kept running on human-authored work. Results are reported **per regime** rather than averaged across a non-homogeneous window — a methodological point worth copying when reporting agent costs.
- Data and code are released openly (DOI: 10.48700/6fgsq-zhp60). Authors: Věnceslav Chumchal, Jakub Koněrza, Jan Kočí.

## Negative Result (and Its Lesson)

The instrumentation designed to answer the team's reliability questions *never emitted anything*. Producer-side instrumentation did not survive deployment; observer-side instrumentation did. A caution for anyone instrumenting agentic pipelines: measure from the outside in, because the code path you are studying will churn under you.

## Relevance to Our Domain

Directly relevant to FinOps-style planning for AI-assisted development: if review plus everything around generation is ~2× implementation cost, budgeting agent pipelines on token-generation estimates alone misses most of the bill. The autonomy metric (no-human-commit rate) is also a practical KPI worth adopting, and the escalation signal is a cheap early-warning indicator for human intervention.

## References

- Paper: https://arxiv.org/abs/2612.01448
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.01448
- Data & code (open release): https://doi.org/10.48700/6fgsq-zhp60
