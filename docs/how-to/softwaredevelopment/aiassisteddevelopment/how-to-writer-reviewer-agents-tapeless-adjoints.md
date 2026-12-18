---
title: Writer-Reviewer Agents for Tapeless Adjoint Code — Verifying Agent-Written
  Scientific Kernels
diataxis: How-to Guide
domain: software-development
topic: ai-assisted-development
source: 'arXiv: Agent-written tapeless adjoints: a rule-constrained writer-reviewer
  procedure for hand-style reverse-mode automatic differentiation in C++ and CUDA
  (arXiv:2612.26419)'
source_url: https://arxiv.org/abs/2612.26419
date: 2026-12-18
keywords:
- knowledge-base
- ai-assisted-development
- software-development
- how-to
---
# Writer-Reviewer Agents for Tapeless Adjoint Code — A Rule-Constrained Protocol for Verified Scientific Kernels

*Editorial note (2026-12-18): re-grounded against the arXiv v1 text after an audit; an earlier version claimed a Fortran codebase, a 58,700-line size, an 82–84/84 test count and specific token-cost figures that could not be found in the paper.*

## Overview
Green, Devereux, Kirner and Naumann (the AD-tooling school behind tape-based differentiation research) show that LLM agents can write **non-trivial numerical kernels** — hand-style, **tapeless reverse-mode adjoints in C++ and CUDA** — provided generation is constrained to a fixed rule set and a **separate reviewer agent** audits the result against executable ground truth. Targets include classical numerical kernels and twelve functions from **MAGRATHEA**, an open-source planetary-interior modelling code: **every target ultimately received a verified adjoint**.

## Problem Statement
Tapeless adjoint development is brutal engineering: developers manually reverse each primal operation, recompute intermediates in the second sweep, and thread dual storage through every variable — mechanical but error-prone work where both humans and agents fail silently. Existing tools (OpenAD/F for Fortran 95, Tapenade for Fortran/C) generate machine-style adjoints; the paper targets *hand-style* quality via agents. The real contribution is the **verification protocol**, not just the generated code.

## Procedure (Writer-Reviewer Protocol)
1. **Fix the ground truth first**: executable gradient invariants are the reviewer's only judge — adjoint and forward-mode gradients must agree, checked against central differences. Do not attempt agent-written kernels without them.
2. **Encode the semantics as a fixed rule set**: the paper uses **nine rules in three local groups** (R1–R3 establish a reversible statement sequence — single assignment, no self-overwriting dependencies; the remaining groups govern recomputation and dual handling). The writer applies rules; it is never asked to "just write the adjoint".
3. **Writer agent generates** the adjoint per rule (C++/CUDA, hand-style).
4. **Reviewer agent audits** code against the test tiers, cross-checking AD semantics per rule; **reviewer consistency** is itself measured as an experiment (V-level), alongside hidden tests that the writer never sees.
5. **Evaluate in tiers**: Tier A GradBench, Tier B classical numerical kernels, Tier C MAGRATHEA functions, Tier D maintenance + ablations (rule ablation D2, CUDA variant V4) — ablations show which rules carry the correctness.
6. **Ship with dual verification**: near-machine-precision gradient agreement + performance benchmarked fairly (single pinned CPU core, g++ -O2, primal/adjoint calls interleaved, median of 20 passes).

## Results
- Every target (classical kernels + 12 MAGRATHEA functions) ultimately reached a **verified adjoint**; adjoint/forward-mode gradients agreed to **near machine precision** in both stages, with central-difference discrepancy checks.
- The procedure's economics (execution time, memory, verification effort, **token cost trade-offs**) are analysed explicitly; the reviewer pass dominates effort (paper-level magnitude, figures not restated here).

## Relevance to Our Domain
Strongest evidence yet in our line that **agent-written numerical code is trustworthy only under independent verification** — the concrete instantiation of the verification-gate response to [[explanation-nobody-reads-code-time-for-software-engineering]]. Directly useful pattern for the user's CFD/AD work (NSCBC/CAFD Python tools): rule-constrained writer + test-driven reviewer + tiered hidden-test audit is a reusable recipe for agent-generated differentiable kernels.

## References
- Paper: https://arxiv.org/abs/2612.26419
- Related: explanation-nobody-reads-code-time-for-software-engineering, reference-ccfbench-llm-code-review-reliability
