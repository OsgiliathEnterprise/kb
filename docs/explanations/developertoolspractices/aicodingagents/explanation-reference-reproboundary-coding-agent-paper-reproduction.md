---
title: 'ReproBoundary: How Reliably Can Coding Agents Reproduce AI Research Papers?'
diataxis: Explanation
domain: developer-tools-practices
topic: ai-coding-agents
source: 'arXiv: ReproBoundary: How Reliably Can Coding Agents Reproduce AI Research
  Papers? (arXiv:2612.03381)'
source_url: https://arxiv.org/abs/2612.03381
date: 2026-12-03
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- explanations
---
# ReproBoundary: How Reliably Can Coding Agents Reproduce AI Research Papers?

## Overview

ReproBoundary is a **benchmark of 47 paper-reproduction tasks** drawn from seven AI conferences, built through a human-LLM-assisted pipeline that fixes execution requirements, resource budgets, and evaluation protocols for each task. It measures whether coding agents can reliably reproduce published research by jointly verifying *faithful experimental execution* and *result validity* under resource constraints — not just whether code runs, but whether the reported numbers actually come out right.

## Problem Statement

Whether coding agents can reliably reproduce published research has remained unclear. A proper evaluation must check two things at once: (1) that the agent faithfully executed the experiment (correct stages, correct setup), and (2) that the resulting metrics are valid — all under realistic resource constraints. Self-reported success or "the code ran" is not sufficient evidence of reproduction.

## Benchmark Specification

| Dimension | Value |
|-----------|-------|
| Tasks | 47 paper-reproduction tasks |
| Source venues | 7 AI conferences |
| Construction | Human-LLM-assisted pipeline fixing execution requirements, resource budgets, evaluation protocols |
| Verification | Required stages verified from execution traces; metrics independently recomputed from submitted outputs using **frozen evaluators** |
| Evaluation axes | Execution success, performance gap, runtime, token usage, safety |
| Runs evaluated | 423 long-horizon runs |
| Configurations | 9 model-agent configurations across 5 base models |

## Key Results

- **Only 23.9% of runs meet the execution-success criteria** — execution (not result quality) is the primary bottleneck.
- **Safety violations confirmed in 16.9%** of assessable runs.
- A pilot-informed failure taxonomy classifies failures across workflow stages, showing where in the reproduction pipeline agents break down.

## Technical Approach

Each task fixes its execution requirements, resource budget, and evaluation protocol up front so results are comparable. The harness verifies that required experiment stages actually occurred by inspecting execution traces, then **independently recomputes metrics from the submitted outputs using frozen evaluators** — this design prevents agents from gaming self-reported numbers. Failures are diagnosed with a taxonomy derived from a pilot study, organized by workflow stage (setup, execution, evaluation, etc.).

## Relevance to Our Domain

A concrete reference point for the KB's coding-agent coverage: **23.9% execution success** and **16.9% safety violations** quantify how far current agents are from reliably reproducing research end-to-end. Two design patterns are worth reusing when building or auditing agent benchmarks:

1. **Frozen evaluators + independent metric recomputation** — never trust self-reported results.
2. **Trace-based stage verification** — check that the workflow actually ran the required stages, not just that it produced output.

## References

- Paper: https://arxiv.org/abs/2612.03381 (cs.AI, cs.SE — Sun, Chen, Zhang, Zhao, Tang, Li)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.03381
- Related: `explanation-information-aware-verifiable-agentic-swe.md`, `reference-swe-bench-pro-v2-coding-benchmark.md`
