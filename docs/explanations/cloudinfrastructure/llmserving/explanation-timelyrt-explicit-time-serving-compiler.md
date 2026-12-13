---
title: 'TimelyRT: Compiling LLM Serving Engines with Explicit Time'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: TimelyRT: Compiling LLM Serving Engines with Explicit Time (arXiv:2612.14413)'
source_url: https://arxiv.org/abs/2612.14413
date: 2026-12-10
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# TimelyRT: Compiling LLM Serving Engines with Explicit Time

## Overview
TimelyRT is a compiler that generates bespoke LLM serving engines from modular *model*, *method*, and *hardware* specifications instead of hand-porting between frameworks. Its core idea is to make **logical time an explicit language construct** (`t`), so the compiler — not handwritten host code — derives buffer lifetimes, CUDA stream events, and cross-stream timing.

## Problem Statement
Serving performance depends jointly on model architecture, inference method, and hardware. Today's general-purpose frameworks split a host scheduler from a model runner behind a fixed interface, which costs cross-layer porting effort, wastes hybrid state, and creates GPU resource conflicts. Existing graph compilers and kernel languages optimize only *within* a single step or kernel, leaving state lifecycle and cross-stream timing in manual host code.

## Key Contribution
- A DSL ("Timely") that pairs single-request math with per-axis state formats and an **explicit logical time variable `t`**, statically checked for readiness well-formedness, slice safety, and deadlock freedom.
- A unified IR that **eliminates the scheduler/runner boundary** by co-generating a single-table host runtime together with fused kernels.
- Derivation of buffer lifetimes and stream events from `t` plus hardware rules, co-optimizing memory, compute partitions, and batch schedules in one pass.

## Technical Approach
The author/compiler flow takes three independent spec modules (model, inference method, target hardware). Programs in Timely express per-request computation and per-axis state layout annotated with logical time; static checks reject ill-formed pipelines before compilation. Over the TimelyRT IR, codegen emits one merged host runtime table (no separate scheduler process boundary) and fused kernels whose stream events are synthesized from the time annotations.

## Results
- Engines for dense, MoE, and hybrid models compile from **113–150 lines of Timely** in 13–23 s, with **23–55× less porting code**.
- Up to **1.85× higher throughput** and **7.6× lower p95 latency** versus vLLM and SGLang.

## Relevance to Our Domain
This is the serving-stack answer to the "framework tax" we track in the KB (see XPool, VelServe, Evolving Infra notes): treating time as a first-class compiled quantity attacks exactly the tail-latency and porting-cost problems that hand-tuned schedulers in vLLM/SGLang forks solve per-team. Worth understanding before evaluating bespoke serving engines for agent workloads.

## References
- Paper: https://arxiv.org/abs/2612.14413 (v1, 9 Dec 2026; cs.DC; 15 pp.)
- Authors: Zhuohang Bian, Xuxiao Yang, Zhuoran Li, Ruiyang Ma, Teng Ma, Zhe Zhou, Youwei Zhuo
- Related: [[reference-stint-productive-preemption-long-output]], [[explanation-velserve-tail-calibrated-scheduling]], [[how-to-evolving-infra-agent-adaptive-serving]]
