---
title: 'Six Pitfalls in Measuring the Cost of Coding Agents: Evidence from a Cross-provider
  Study of Code Mode'
diataxis: Explanation
domain: developer-tools-practices
topic: ai-coding-agents
source: 'arXiv: Six Pitfalls in Measuring the Cost of Coding Agents: Evidence from
  a Cross-provider (arXiv:2612.15434)'
source_url: https://arxiv.org/abs/2612.15434
date: 2026-12-10
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- explanations
---
# Six Pitfalls in Measuring the Cost of Coding Agents — Lookup Reference

> **Correction (2026-12-10, KB Zookeeper audit):** the original version listed a different set of six pitfalls (harness effects, hidden effort, non-comparable cost units, provider telemetry, non-deterministic interfaces) and a study setup of Claude Code/Codex/OpenCode/Amp on SWE-bench-Live/Terminal-Bench. None of that is in the paper. Rewritten from the arXiv:2612.15434v1 abstract.

## Overview
Max Reischl & Alexander Feurer audit how coding-agent **cost** is actually measured: benchmarks now report dollars beside accuracy, but cost is usually estimated from token counts and **one provider's price list, one task suite, one run, one execution order**. Their study compares **code mode (programmatic tool calling)** against **native tool calling** across **six models from five providers** plus **four open-source harnesses**, on **two task suites (8,520 planned cells)**, under a **pre-registered protocol**, with every request metered at a gateway that records each provider's usage and cache accounting.

## The Six Pitfalls (verbatim from the abstract)
1. **Token volume is not cost** — pricing tokens without cache accounting **reverses the sign** of the code-mode effect for 3 of 6 models.
2. **Cache configuration is part of the treatment** — moving the cache breakpoint made the same matrix **3.4× cheaper**.
3. **Accounting can be missing** — on one compatibility endpoint **128.1 M input tokens arrived without a cache split**, and the authors' own cost tool **over-reported spend**.
4. **Execution order carries cost** — one configuration's cost varied **1.75–3.82×** depending on its run slot.
5. **Cost without quality misleads** — on one model code mode looked 54 % dearer per task but was **101 % dearer per *solved* task** (it solved 46 vs 60 of 62).
6. **One suite is not enough** — two interleaved collections of identical requests differed by **5.3 %**, and the pre-registered replication on a second suite **failed for all four providers**.

## Headline (conditionally real) results
On the second suite only, code mode was cheaper per task for **DeepSeek (−21.8 %)** and **gpt-6-luna (−16.6 %)**; both intervals exclude zero, survive Holm correction, and reproduce under a counterbalanced re-run — **neither saving appears on batch 1** (which is exactly pitfall 6 in action).

## How to Use This Note
Use the six pitfalls as a **review checklist** before trusting any coding-agent cost figure: demand cache-aware pricing, fixed/randomized run order, cost-per-solved-task, ≥2 independent suites, and an independently metered gateway rather than provider self-reports.

## References
- Paper: https://arxiv.org/abs/2612.15434 (v1, 9 Dec 2026; cs.SE; 23 pp.)
- Authors: Max Reischl, Alexander Feurer
- Code, data, logs (gateway + analysis released): https://github.com/Max6617/agent-cost-pitfalls
- Related: [[reference-openforge-bench-coding-agent-evaluation]], [[explanation-microagents-latency-informed-parallel-planning]]
