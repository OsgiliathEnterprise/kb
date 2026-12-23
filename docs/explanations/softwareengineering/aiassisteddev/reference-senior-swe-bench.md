---
title: 'Senior SWE-bench: Agentic Software Engineering with Verified Execution'
diataxis: Explanation
domain: software-engineering
topic: ai-assisted-dev
source: 'arXiv: Senior SWE-bench: Agentic Software Engineering with Verified Execution
  (arXiv:2612.35119)'
source_url: https://arxiv.org/abs/2612.35119
date: '2026-12-23'
keywords:
- knowledge-base
- ai-assisted-dev
- software-engineering
- explanations
---
# Senior SWE-bench — Benchmark for Senior-Level Coding Agent Evaluation

## Overview

Senior SWE-bench evaluates coding agents on tasks associated with senior software engineers: building features from underspecified requirements, diagnosing bugs from user-reported symptoms, and producing code that meets broader codebase standards. It uses 100 tasks and two grading mechanisms intended to assess both behavioral correctness and code quality.

## Benchmark Specification

- **Tasks:** 100 total, with 50 public and 50 held-out to reduce contamination.
- **Task types:** `design-and-build` tasks based on user stories and `investigate-and-fix` tasks involving complex bug diagnosis and repair.
- **Specification level:** naturally underspecified instructions; on average, 26% of the median length of instructions in SWE-Bench Pro.
- **Correctness grading:** a verification agent writes verifier tests adapted to each solution.
- **Quality grading:** a taste judge assesses code quality in a grounded manner.
- **Evaluation:** 46 frontier agent configurations.

## Why Existing Benchmarks Fall Short

Pre-written verifiers require a fully specified interface, while LLM-as-a-judge grading gives up the reliability of executing code. Senior-level work admits many valid solutions that differ in quality, so neither approach reliably captures the full task.

## Results

- Best behavioral-correctness `avg@3`: **60.7%**.
- Best overall `avg@3`, which also considers taste: **34.6%**.
- Correctness and taste rankings often diverge for frontier agents.

The gap between the two scores shows why behavioral correctness alone is insufficient for evaluating senior-level agent work.

## Relevance to Our Domain

Relevant to AI-assisted software development and coding-agent evaluation. The benchmark provides concrete task counts, grading mechanisms, instruction specifications, and `avg@3` results for comparing agents beyond simple bug-fix correctness.

## References

- Paper: https://arxiv.org/abs/2612.35119
- DOI: https://doi.org/10.48550/arXiv.2612.35119
- Project page: https://senior-swe-bench.snorkel.ai
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.35119
