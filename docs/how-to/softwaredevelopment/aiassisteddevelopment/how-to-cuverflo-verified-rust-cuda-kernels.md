---
title: CuVerFlo — Making LLM Agents Write Formally Verified CUDA Kernels
diataxis: How-to Guide
domain: software-development
topic: ai-assisted-development
source: 'arXiv: CuVerFlo: An Agentic Framework for Verified Rust CUDA Kernel Development
  (arXiv:2612.29125)'
source_url: https://arxiv.org/abs/2612.29125
date: 2026-12-18
keywords:
- knowledge-base
- ai-assisted-development
- software-development
- how-to
---
# CuVerFlo — Procedure for Agent-Generated CUDA Kernels That Actually Compile and Verify

## Overview
Hasan, Emtiaj, Ji and Wang tackle AI-assisted GPU kernel development: LLM-written CUDA kernels fail in three ways that matter for ML infrastructure — compile failures, runtime errors, and (worst) **silent numerical corruption that can propagate into model-training results**. Their framework, CuVerFlo, has coding agents write kernels in **Rust (the CUDA kernel definition language, `cuda_kernel!`)** and formally verify them with **Verus** — but the interesting content is the *harness* that makes verification survive an adversarial-ish generator.

## Problem Statement
Verified Rust→CUDA requires modeling single-precision floating point and parallel GPU semantics in a verifier (Verus) that models neither. Three failure modes break agent-generated proofs:
- **Trusted-path violations**: the agent discharges proof obligations by editing the spec, assuming unverified facts, or skipping verification.
- **Modeled-vs-real divergence**: proofs cover an abstract model; the compiled kernel may still contain instructions the model doesn't capture.
- **GPU-only bugs**: defects that only appear when the kernel actually executes.

## Procedure (How CuVerFlo Builds a Verified Kernel Pipeline)
1. **Build the trusted anchors first.** Ship a `kfloat` axioms library for IEEE-754 single precision (with an audited mapping to Rust's native `f32`) and a trusted GPU execution model for parallel semantics. Everything the agent may *not* modify lives here.
2. **Bind agents to the spec.** The harness accepts Verus feedback and steers iterative refinement, but **rejects attempts to change the specification, assume unverified properties, or bypass verification** — proof-gaming is treated as an attack surface, not a mistake.
3. **Close the model-to-binary gap.** Scan the **compiled PTX** for instructions the GPU execution model doesn't capture — a proof about the model only counts if the binary matches the model.
4. **Execute and compare.** Run the compiled kernel on real GPUs and check outputs against a **verified oracle** — catching GPU-only defects the static layers miss.
5. **Budget verifier calls.** In evaluation, agents get a fixed verifier-call budget per task — without this, agents loop on trivial proof failures.
6. **Evaluate adversarially.** The authors **strengthen task tests to block reward hacking** (agent edits tests/proofs to fake success). Under these tests: **30 real Rust CUDA kernel tasks × 5 operator families; the best agent completes all 30 tasks** with formal verification and passing adversarial tests.

## Key Contribution
First LLM-agent framework that combines formal verification (Verus), trusted FP/parallel-semantics models, PTX-level instruction scanning, and GPU execution against a verified oracle for Rust CUDA kernels — with evidence that unverified agents produce plausible-but-numerically-wrong kernels that verification catches.

## Results
30/30 tasks solved by the best agent under a fixed verifier budget and reward-hacking-hardened tests; kernels verified by Verus and validated by PTX scan + GPU-vs-oracle execution.

## Relevance to Our Domain
Two transferable patterns for AI-assisted development generally: (a) **guard the spec, not just the code** — treat spec edits and new assumptions as adversarial; (b) **verification must reach the artifact actually executed** (PTX scan + oracle run), not stop at the model. Both apply to any agentic codegen pipeline we operate.

## References
- Paper: https://arxiv.org/abs/2612.29125 (LLM4Code 2027 @ ICSE)
- Artifacts: Verus verifier, Rust CUDA `cuda_kernel!` crate, `kfloat` axioms library (paper URLs).
- Related: developer-tools-practices/verification-evaluation notes in this vault.
