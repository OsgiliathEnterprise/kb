---
title: 'KCert: Verified GPU Kernel Compilation for Agentic Kernel Optimization — What
  It Changes'
diataxis: Explanation
domain: ai-machine-learning
topic: resource-optimization
source: 'arXiv: KCert: A Verified Optimizing Compiler for GPU Kernels (arXiv:2612.18795)'
source_url: https://arxiv.org/abs/2612.18795
date: 2026-12-11
keywords:
- knowledge-base
- resource-optimization
- ai-machine-learning
- explanations
---
# KCert: Verified GPU Kernel Compilation for Agentic Kernel Optimization

## Overview
KCert is a **verified MLIR-to-MLIR GPU compiler** designed for a world where AI agents generate and optimize kernels. Instead of trusting numeric spot-checks, every optimization is a **pass proved once in Rocq** against a formal GPU execution model; untrusted agents then compose these passes, and *every accepted kernel is memory-safe, race-free, and refines its reference bit-for-bit or within a proved error bound* — for all inputs its contract admits, not sampled ones.

## Problem Statement
Agentic kernel generation (KernelBench-style) validates correctness only by testing sampled inputs, which wrong kernels routinely pass. Equivalence checkers verify finished kernels one at a time, for fixed shapes, and flat-PTX approaches blow up on large tensors while treating floats as exact reals. There was no way to make *the optimization process itself* trustworthy while agents drive it.

## Key Contribution
- **Pass-level verification**: each transformation ships a rewrite + executable validator, both extracted from Rocq proofs covering thread interleavings, barriers, shared memory, bit-level integer wrap, and IEEE-754 rounding (via Flocq). Guarantees (memory safety, race freedom, deadlock freedom, termination, refinement) compose across pass sequences.
- **Millisecond gating for agent search**: validators check symbolic preconditions with no solver, no compilation, no GPU run (~3 ms per GEMM proposal from 32³ to 4096³), making "verify every step" viable inside an agentic loop.
- **Pass library bootstrapped by agents**: 250 KernelBench kernels yielded **96 verified passes**; a separate compiler agent can extend the library — it writes the rewrite, validator, and proof, while KCert fixes the theorem statements and an automated merge gate rejects `Admitted` proofs or unlisted axioms.
- **Contract-based semantics**: kernels carry a caller contract (sizes, alignment, aliasing) with a witness input to block vacuous proofs; numerical policies compose error bounds through proved amplification (Lipschitz) constants for eleven operator families.

## Results
- Geometric-mean speedups **1.31–2.10× over PyTorch Eager**, **1.22–1.42× over torch.compile** (Levels 1–3, A100 + Hopper); win/parity on 389/400 Level-1/2 results.
- Extending an agentic framework to **search pass schedules instead of generating CUDA** passed held-out correctness checks on **all 25 evaluated tasks** while cutting **LLM API costs 30–41%**.
- Hardware falsification testing exposed undocumented behavior: `div.approx.f32` and `lg2.approx.f32` exceed NVIDIA's documented error bounds (A100), and **TF32 Tensor Cores flush small subnormals to zero** (A100 + GH200).
- Proved error bounds below KernelBench's 1e-2 tolerance for 87.5% of certified TF32 tasks (median 1.96e-3).

## Trade-offs & Trust Boundaries
TCB: MLIR printer fidelity, Rocq checker/extraction, OCaml compiler, and downstream mlir-opt/LLVM/ptxas/CUDA; hardware error bounds for fast-math/Tensor-Core ops remain tested assumptions, not proofs. TF32 kernels typically skip O(n) input-range checks, pushing a bounded-magnitude obligation to callers.

## Relevance to Our Domain
Reframes agentic coding for kernels: the agent's role shifts from writing CUDA to *composing certified transformations*, which is both cheaper and auditable — a concrete pattern for making LLM-generated infrastructure code trustworthy (see [[explanation-tether-verified-policy-engine]] for a parallel verification-driven-control idea).

## References
- Paper: https://arxiv.org/abs/2612.18795 (cs.PL)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.18795?fields=title,citationCount,year
- Related in vault: `ai-machine-learning/resource-optimization/`, `ai-machine-learning/agent-architecture/`
