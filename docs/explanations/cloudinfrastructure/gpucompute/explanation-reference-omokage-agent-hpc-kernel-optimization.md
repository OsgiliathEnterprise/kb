---
title: 'Omokage: Understanding How Agents Develop and Optimize HPC Kernels on GPUs'
diataxis: Explanation
domain: cloud-infrastructure
topic: gpu-compute
source: 'arXiv: Omokage: Understanding How Agents Develop and Optimize HPC Kernels
  on GPUs (arXiv:2611.39217)'
source_url: https://arxiv.org/abs/2611.39217
date: 2026-12-01
keywords:
- knowledge-base
- gpu-compute
- cloud-infrastructure
- explanations
---
# Omokage: Understanding How Agents Develop and Optimize HPC Kernels on GPUs

## Overview
Omokage is a sandbox-based inspection framework for evaluating how general coding agents optimize GPU high-performance-computing (HPC) kernels — measuring *how* agents optimize code, not just end-to-end speedups under fixed budgets. The study runs 28 models across four agent products (Claude Code, Antigravity, Codex, OpenCode) on NVIDIA B300 GPUs, porting 30 PolyBench kernels from serial C to CUDA without a budget limit, and verifies results numerically rather than trusting self-reported speedups.

## Problem Statement
Existing evaluations of coding agents in performance engineering mostly report end-to-end speedups under fixed budgets. They do not examine *how* agents optimize code — which techniques they apply, whether they exceed validated performance bounds, or how their traces compare to traditional performance-engineering workflows.

## Key Contribution
- **Omokage framework**: isolates execution, hides ground truth from the agent, pairs deterministic verification with LLM-assisted bug reproduction, and analyzes the code and execution traces an agent leaves behind.
- **Verification policy**: floating-point solutions are checked against a higher-precision reference; integer solutions are verified exactly. Attainment is measured against researcher-validated roofline bounds.
- A large cross-product evaluation: 28 models × 4 agent harnesses × 30 PolyBench kernels on B300, no budget limit.

## Technical Approach
The sandbox hides the reference implementation and ground-truth performance numbers, so agents cannot cheat by copying or targeting a known bound. After each run, Omokage deterministically verifies numerical correctness (higher-precision FP reference / exact integer check) and then analyzes agent behavior from code diffs and execution traces — looking for quantitative performance modeling, hypothesize-implement-verify loops, profiler usage, and algorithm-level changes.

## Results
- **Gemini 4 Neon** reaches a geometric mean of **2.0× the roofline bound**; **Opus 5.5** reaches **1.6×**; the best open-weight model, **Kimi K3**, reaches only **0.32×**.
- Frontier models exceed the validated bound through *unprompted* reduced precision with accuracy recovery, temporal blocking, and algorithm changes; the three flagship models each change the algorithm on up to five kernels.
- At test time: Neon is stronger at algorithmic optimizations; Opus 5.5 at kernel optimizations exploiting hardware features.
- Trace analysis: quantitative performance modeling plus a hypothesize-implement-verify loop appear consistently together in the four large Claude models and Gemini 4 Neon. However, unlike traditional performance-engineering workflows, **most models rarely use a profiler even when enabled**, and using one makes kernels faster about as often as slower.

## Relevance to Our Domain
A concrete data point for our GPU-compute and AI-assisted-development coverage: agent-generated CUDA can beat researcher-validated roofline bounds on frontier models, but open-weight models lag by an order of magnitude, and the "profiler is optional" finding is a caution for anyone building agentic performance-engineering pipelines. The verification design (hide ground truth + deterministic numeric check) is a reusable pattern for any agent benchmark where self-reported metrics are untrustworthy.

## References
- Paper: https://arxiv.org/abs/2611.39217
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.39217
- Related agent-kernel benchmarks: HPCAgent-Bench (https://arxiv.org/abs/2610.20673); AMD AgentKernelArena; KernelBench-Mega (https://kernelbench.com/mega)
- Related KB notes: AscendGYM (NPU kernel benchmark); KernelOPT (agentic GPU kernel optimization)
