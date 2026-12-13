---
title: 'Blaze: Portable ML Compilation From Plain Loops for Humans and Agents'
diataxis: Explanation
domain: cloud-infrastructure
topic: gpu-compute
source: 'arXiv: Blaze: Portable ML Compilation From Plain Loops for Humans and Agents
  (arXiv:2612.13627)'
source_url: https://arxiv.org/abs/2612.13627
date: 2026-12-09
keywords:
- knowledge-base
- gpu-compute
- cloud-infrastructure
- explanations
---
# Blaze: Portable ML Compilation From Plain Loops for Humans and Agents

## Overview
Manjeet Singh (arXiv 2612.13627, independent research; open-source compiler release planned for Dec 2026) presents **Blaze**, a compiler stack that takes ML operators as what they fundamentally are — simple mathematical loops — and hides hardware-specific memory hierarchies, matrix instructions and thread synchronization behind automatic lowering. The goal is portable, verified fast kernels from plain source, writable and checkable by both humans and coding agents.

## Problem Statement
Existing kernel languages mix hardware detail directly into operator source: changing a tile size forces coordinated edits across pointer math, shared-memory swizzles, and barriers — and leaves memory safety and backward passes unverified and locked to a single vendor.

## Technical Specification

| Component | Detail |
|-----------|--------|
| Kernel source | **`.blz`** — a typed loop language of plain scalar loops over typed views |
| Scheduling | **Lum (`.lum`)** — a declarative schedule language; `blaze_tile.pipeline` schedules execution pipelines from probed hardware tables |
| Compiler | MLIR-based; lowers to one hardware-neutral tile program (`blaze_tile.program`) |
| Differentiation | Loops differentiated ahead of fusion (`--autodiff`) |
| Quantization | 23-format quantization registry |
| Backends (6 native) | NVIDIA CUDA/PTX, AMD ROCm/HSACO, Apple Metal, Arm SME, x86-64/NEON CPUs, Apple Neural Engine (ANE) |
| Output | Standalone C-ABI shared libraries with `@graph` capture and replay |
| Verification (4 stages) | 1. Checkpoint header checks via `verify-spec`; 2. 22 hash-anchored **Lean 4** compiler theorems; 3. Per-compile **Z3** + IR checks via `--verify`; 4. Dual-emitted float64 shadow runs |

## Key Results
- Across NVIDIA Blackwell and Ada GPUs, AMD Instinct MI350X, Apple Silicon, and x86-64 CPUs — **with zero vendor math libraries linked** — Blaze matches or outperforms specialized inference engines, torch.compile (TorchInductor), and on-device training frameworks.
- Enables **live C++17 online speculative draft training** from the same stack.
- Supports **compact, safe schedule search for coding agents** — the plain-loop format plus staged verification gives agents a legible, machine-checkable kernel-authoring target.

## Relevance to Our Domain
Blaze is a case study in *agent-legible infrastructure*: plain loops plus four verification stages turn kernel authoring into a task coding agents can do safely, and its six-backend coverage from one source is directly useful for heterogeneous GPU/CPU serving fleets. The Lean 4 + Z3 + shadow-run verification pattern is a reusable model for validating agent-generated performance code.

## References
- Paper: https://arxiv.org/abs/2612.13627
- Related: [[explanation-joule-power-wall-tensor-core-kernels]], [[explanation-agent-memory-scaling-laws-verified-trainium-kernels]]
