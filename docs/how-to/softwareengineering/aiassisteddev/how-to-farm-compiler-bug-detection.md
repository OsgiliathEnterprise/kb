---
title: 'FARM: Cost-Effective Compiler Bug Detection via Agentic Reasoning and CPU
  Co-Allocation'
diataxis: How-to Guide
domain: software-engineering
topic: ai-assisted-dev
source: 'arXiv: FARM: Cost-Effective Compiler Bug Detection via Agentic Reasoning
  and CPU Co-Allocation (arXiv:2612.37731)'
source_url: https://arxiv.org/abs/2612.37731
date: 2026-12-23
keywords:
- knowledge-base
- ai-assisted-dev
- software-engineering
- how-to
---
# FARM — Compiler Bug Detection with CPU Co-Allocation

## Overview

FARM addresses a throughput paradox in LLM-based compiler wrong-code testing. A deterministic C program without undefined behavior can be used to detect wrong code by comparing outputs at `-O0` and `-O3`. Naively offloading work to CPUs reduces token cost and increases candidate volume, but it can also reduce the number of distinct valid bugs found.

## Problem Statement

Expensive LLMs dynamically write new test generators, while CPU execution is an essential physical check. That check has sparse, delayed, and noisy feedback, especially when undefined behavior is involved. The result is a two-level orchestration problem: generating candidates and validating them must be coordinated without sacrificing validity or cost.

## Key Contribution

- Presents FARM, a decoupled compiler-testing framework.
- Combines soft-doubling Thompson Sampling, validity-gated scheduling, event-triggered builder callbacks, and four-level lazy online deduplication.
- Separates short-context execution from expensive LLM generation.
- Evaluates both per-run LLM cost and end-to-end yield under exact single-commit bisection.

## Technical Approach

A high-level workflow is:

1. Generate deterministic wrong-code candidates with coding agents.
2. Decouple CPU execution from expensive LLM generation.
3. Allocate CPU work with soft-doubling Thompson Sampling.
4. Gate scheduling on validity signals and use event-triggered builder callbacks.
5. Deduplicate candidates lazily online at four levels.
6. Measure bug yield and cost using exact single-commit bisection.

The abstract does not provide implementation pseudocode or all scheduling parameters; consult the paper for those details.

## Results

- Naive CPU offloading increases candidate volume **3.6×**, but validity falls from **68% to 22%** and finds fewer distinct valid bugs than standalone Claude Code.
- Across **28 paired dual-rater GCC runs**, decoupled short-context execution reduces per-run LLM cost by **42–47%** versus standalone Claude Code.
- In a **16-run end-to-end comparison**, 2-worker FARM leads every arm under exact single-commit bisection in mean yield, cross-run bug union, and cost per valid bug: **$2.84 versus $13.16** for standalone Claude Code.
- The paper cautions that small-sample variance remains wide.
- Across its project, the agents filed **218 real-world bug reports**: **156 confirmed** and **68 fixed**. This includes **107 GCC wrong-code reports** (87 confirmed, 36 fixed), **71 LLVM reports** (44 confirmed, 15 fixed), and **40 reports** across Solidity compilers, SMT solvers, and CompCert (2 fixed).

## Relevance to Our Domain

This is relevant to AI-assisted software engineering, compiler testing, and resource-aware agent orchestration. It also illustrates why raw candidate throughput is not a sufficient metric: validity and cost per valid bug matter more.

## References

- Paper: https://arxiv.org/abs/2612.37731
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.37731
