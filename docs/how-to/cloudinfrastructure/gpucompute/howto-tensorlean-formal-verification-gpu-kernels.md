---
title: 'TensorLean: Formal Verification of Production GPU Kernels'
diataxis: How-to Guide
domain: cloud-infrastructure
topic: gpu-compute
source: 'arXiv: TensorLean: Formal Verification of Production GPU Kernels (arXiv:2612.05654)'
source_url: https://arxiv.org/abs/2612.05654
date: 2026-12-05
keywords:
- knowledge-base
- gpu-compute
- cloud-infrastructure
- how-to
---
# TensorLean: Formal Verification of Production GPU Kernels

## Overview
TensorLean is the **first framework to formally verify production GPU kernels** — a milestone, because formal verification has never before reached this class of code. GPU kernels are the computational core of modern AI systems, and a single correctness bug in one can silently corrupt frontier models and ML frameworks. The framework verifies a kernel's *compiled PTX* against **tensor-level specifications that can be shared across kernels and their thousands of instantiated versions**, which is what keeps the manual effort tractable at production scale. Its evaluation on real FlashAttention, DeepGEMM, and Liger Kernel code found **66 previously unknown correctness bugs**.

## Problem Statement
Formal verification promises guarantees over *all* inputs, launch configurations, and thread schedules — but it has historically been infeasible for production GPU kernels. The obstacles are (a) the enormous combinatorial space of concurrent execution (inputs × grid/block configs × warp interleavings), (b) the need to reason about the low-level PTX that actually runs, and (c) the fact that a single kernel is instantiated thousands of times, so per-instance manual proofs do not scale. TensorLean addresses all three.

## Key Contribution
- **Shared tensor-level specifications**: specs are written at the tensor level and reused across kernels and their many instantiations, dramatically reducing per-instance manual effort.
- **Symbolic happens-before graph over formalized PTX semantics**: from the kernel's PTX, the framework builds a graph that captures *all* valid inputs, launch configurations, and concurrent schedules in a single run — turning an unbounded concurrency space into something analyzable.
- **Two-stage correctness proof**:
  1. First verify **data-race freedom** and **termination**, reducing the concurrent execution to a finite set of sequential executions.
  2. Then use a **push/pull model** to compute PTX memory updates and prove **functional correctness against the specification over the reals** with an SMT solver.
- **Floating-point extension**: extends the real-valued guarantee to actual floating-point PTX via **inductive round-off bound inference**.
- **Scalability machinery**: automatically infers tile-loop invariants and decomposes proof goals using user-provided assertion hints.
- **Mechanized foundation**: the formalization of PTX semantics and its soundness proofs are mechanized in **Lean 4**.

## Technical Approach
The pipeline is: take production kernel → compile to PTX → build a symbolic happens-before graph capturing the full concurrency space under formalized PTX semantics → prove data-race freedom + termination (reducing concurrency to finitely many sequential traces) → compute memory updates with a push/pull model → discharge functional correctness against the shared tensor-level spec via SMT → extend to floating-point with inductive round-off bounds. Tile-loop invariant inference and assertion-hint decomposition keep individual proof goals small enough to automate at scale.

## Results
- Evaluated on **2,078 kernel instances** covering **all 143 kernels** in **FlashAttention-2/-3/-4**, **DeepSeek's DeepGEMM**, and **LinkedIn's Liger Kernel**.
- Proved **1,180 instances correct**.
- Discovered **66 unique, previously unknown correctness bugs** across **888** of the remaining instances; all were reported to the developers.

## Relevance to Our Domain
A landmark for the KB's **GPU compute** and **formal verification** coverage. The practical takeaway is concrete: even flagship, widely-deployed kernels (FlashAttention, DeepGEMM) contain latent correctness bugs that only formal methods surfaced — a strong argument for including kernel-level verification in AI systems QA. The shared-spec + happens-before-graph design is the reusable idea: it is what makes formal verification of *instantiated* GPU kernels tractable rather than a one-off heroic proof.

## References
- Paper: https://arxiv.org/abs/2612.05654 (v1, submitted 2026-12-03; primary cs.PL)
- Authors: Wei Qiang, Ganxiang Yang, Yi Rong, Ronghui Gu (Qiang & Yang contributed equally; verified vs arXiv abs page 2026-12-05)
- Code (formalized PTX semantics + machine-checkable Lean 4 proofs): https://github.com/TensorLean/TensorLean (verified live 2026-12-05)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.05654

## Status (verified 2026-12-05)
Title and abstract verified against the arXiv API metadata fetched 2026-12-05. Content derived from the published abstract; no new empirical claims introduced beyond what the paper states.
