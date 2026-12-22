---
title: 'DeeperSWE: Same Repository, Deeper Tasks for Coding Agents'
diataxis: Explanation
domain: developer-tools-practices
topic: ai-coding-agents
source: arXiv
source_url: https://arxiv.org/abs/2612.30583
date: '2026-12-22'
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- explanations
---
# DeeperSWE: Same Repository, Deeper Tasks for Coding Agents

**Authors:** Sicong Li, Zhaoyang Zhu, Zihan Liao, Luyao Ma, Zhihua Zhang, Lei Liu, Yue Shen, Jian Wang, and Jinjie Gu. **arXiv:** 2612.30583 (cs.CL, cs.AI, cs.SE), submitted 2026-12-18; 27 pages.

## Overview

DeeperSWE is a benchmark and task-expansion method for evaluating coding agents on **deeper, multi-file work in the same repository**. It addresses a limitation of repository-level benchmarks where a task can be solved from a small local change or from information already present in the task context. The paper introduces deterministic **SWE-Carve** expansion and a 64-task multi-file benchmark.

## Reference Facts

- **SWE-Carve** deterministically expands verified task seeds into deeper tasks rather than relying on an agent to invent the expansion.
- The resulting **DeeperSWE** benchmark contains **64 multi-file tasks**.
- The expansion pipeline produced **20,433 instances from 4,504 verified seeds**.
- The authors audited **12,550 failed assertions** and found that **89.8%** were inferable from the available context.
- Across five frontier models, Pass@1 dropped by **17.2–32.8 points** on the deeper tasks.
- On 363 sampled seeds, instances with nonzero reward variance increased from **108 to 218** after expansion.

## Why the Benchmark Matters

A high score on a same-repository task does not necessarily demonstrate deeper software-engineering ability if the needed answer is already inferable from the prompt and repository context. DeeperSWE makes that distinction measurable: it creates tasks requiring broader repository work and reports both the difficulty shift and the remaining reward variability. The audit of failed assertions is also a useful reminder that a failed agent assertion is not automatically an independent, hard-to-reach signal.

## Relevance to Our Domain

This is reference material for coding-agent evaluation and benchmark design. It complements the KB's existing SWE-bench and coding-agent evaluation notes by showing how a benchmark can be expanded without changing repositories, and by quantifying how much of the apparent task difficulty comes from context availability. Use the numbers as benchmark-specific results, not as universal model rankings.

## References

- Paper: https://arxiv.org/abs/2612.30583
- PDF: https://arxiv.org/pdf/2612.30583
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.30583
