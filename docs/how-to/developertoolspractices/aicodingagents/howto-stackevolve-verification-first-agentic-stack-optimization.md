---
title: 'StackEvolve: Autonomous Optimization of AI Systems with Coding Agents'
diataxis: How-to Guide
domain: developer-tools-practices
topic: ai-coding-agents
source: 'arXiv: StackEvolve: Autonomous Optimization of AI Systems with Coding Agents
  (arXiv:2612.16914)'
source_url: https://arxiv.org/abs/2612.16914
date: 2026-12-15
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- how-to
---
# StackEvolve: Autonomous Optimization of AI Systems with Coding Agents

## Overview
StackEvolve is a target-agnostic, **verification-first** framework in which coding agents autonomously optimize live distributed AI systems end to end. It addresses why this is harder than synthesizing standalone kernels: infrastructure drifts, single-run benchmarks are noisy, and a patch that wins the benchmark can silently violate numerical or service contracts.

## Problem Statement
Letting coding agents optimize production AI stacks fails on three fronts: (1) shared infrastructure changes under the agent, (2) benchmark noise produces false positives, (3) speedups that break correctness slip through. Any adoption procedure must neutralize all three before merge.

## How-To: Run Agent-Driven Stack Optimization
Procedure distilled from the paper's architecture:
1. **Isolate parallel agents** in separate git worktrees; coordinate asynchronously via **file-scoped claim leases** and a **subsystem map** so agents don't collide.
2. **Steer with bounded microprobes and profiles** — give agents cheap, scoped measurements instead of full runs.
3. **Gate every acceptance through a frozen four-gate core**:
   - static checks;
   - same-node **interleaved AB/BA benchmarking** with small-sample sequential gating (kills timing false positives);
   - **evidence-only review**;
   - **whole-step rollback** on failure.
4. **Return sealed verdicts and failures to agents as read-only context** so later search rounds compound on prior evidence.
5. Deploy the same core across stacks unchanged, and reuse evolved artifacts across workloads.

## Results
Deployed unchanged on three 8-GPU stacks (verl and Slime for 262k coding-agent RL; vLLM for multi-GPU serving):
- verl coding-agent RL: **2.32×** whole-step speedup (2.18× token-normalized, **2.47× non-environment**) in paired runs; **3.81×** non-environment (**3.09× step**) across snapshots — combining kernel/scheduling patches with agent-engineered speculative decoding and selective routed-expert FP8, while preserving coding accuracy and BF16 rollout-to-actor alignment.
- Reusing evolved verl accelerated 200-step math RL by **1.65×** at matched accuracy.
- The verification core blocked both timing false positives and benchmark-winning invalid patches pre-merge; it transfers unchanged to Slime and vLLM serving.
- Authors' framing: once strict contracts anchor the loop, agents uncover **transferable systems optimizations beyond known recipes**.

## Metadata (verified 2026-12-15)
- Submitted: 2026-12-10 (v1), cs.AI/cs.LG, 28 pages
- DOI: https://doi.org/10.48550/arXiv.2612.16914
- Authors: Haoyu Zheng, Zhengyu Chen, Huaisheng Zhu, Teng Xiao, Jingang Wang, Wenqiao Zhang

## Relevance to Our Domain
A template for trustworthy agentic systems engineering: the frozen four-gate core is the reusable idea for any team letting agents touch perf-critical infra — including our own inference stacks.

## References
- Paper: https://arxiv.org/abs/2612.16914
- Project page: https://chihaya-anon-chan.github.io/StackEvolve/
- Related in vault: `developer-tools-practices/ai-coding-agents/`, `developer-tools-practices/verification-evaluation/`
