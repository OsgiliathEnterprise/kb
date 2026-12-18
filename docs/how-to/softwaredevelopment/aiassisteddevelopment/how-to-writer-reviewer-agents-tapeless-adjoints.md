---
title: Writer-Reviewer Agents for Tapeless Adjoint Code — Verifying Agent-Written
  Scientific Kernels
diataxis: How-to Guide
domain: software-development
topic: ai-assisted-development
source: 'arXiv: Agent-written tapeless adjoints for reverse-mode AD in Fortran: a
  verified adjoint compiler for MAGRATHEA (arXiv:2612.26419)'
source_url: https://arxiv.org/abs/2612.26419
date: 2026-12-18
keywords:
- knowledge-base
- ai-assisted-development
- software-development
- how-to
---
# Writer-Reviewer Agents for Tapeless Adjoint Code — A Reproducible Protocol for Verified Scientific Kernels

## Overview
Brahma (Université de Genève) demonstrates that LLM agents can write **non-trivial numerical kernels** — adjoint (reverse-mode automatic-differentiation) code for the 58,700-line Fortran planetary-interior solver MAGRATHEA — *provided* a separate reviewer agent audits them against existing test infrastructure. The agents produce a **tapeless reverse-mode AD compiler**: the hand-written checkpointing and dual-array machinery disappears, replaced by nine generated code-generation rules, and gradients check out to machine precision.

## Problem Statement
Tapeless adjoint development is brutal engineering: developers manually reverse each primal operation, recompute intermediates in sweep 2, and thread dual storage through every variable. This is exactly the kind of mechanical-but-error-prone work where both humans and agents fail silently — so the paper's real contribution is the **verification protocol**, not just the generated code.

## Procedure (Writer-Reviewer Protocol)
1. **Fix the ground truth first**: ensure the primal solver has a regression/gradient test suite (here: 84 tests) — the reviewer's only judge. Do not attempt agent-written kernels without executable invariants.
2. **Encode the semantic invariants as codegen rules**: instead of asking an agent to "write the adjoint", have it apply a fixed rule set (here 9 rules for reversing each primal operation) — this constrains generation to a verifiable schema.
3. **Writer agent generates** the adjoint module per rule, including sweep-2 recomputation logic and dual-array handling.
4. **Reviewer agent audits** against the full test suite — reading code, running tests, cross-checking AD semantics per rule. The reviewer, not the writer, is the cost center: **227–252K tokens reviewer vs 33–64K tokens writer** per adjoint (~290K total).
5. **Triage failures to tape mode**: run tape-mode cross-validation; residual failures here (2/84) were traced to state restoration in tape mode, i.e. primal-code issues surfaced by the audit rather than adjoint bugs.
6. **Ship with dual verification**: machine-precision gradient checks on a single CPU core + test-suite parity against the manual implementation.

## Results
- 84-test suite: **82–84 passing**; the 2 failures are tape-mode state-restoration issues (primal side), not adjoint defects.
- Gradients at **machine precision** on a single CPU core.
- Full review of the 58,700-line codebase, 228 files; ~290K tokens/adjoint with the reviewer dominating cost.

## Relevance to Our Domain
The strongest evidence yet in our line that **agent-written numerical code is trustworthy only under independent verification** — the concrete instantiation of [[explanation-nobody-reads-code-time-for-software-engineering]]'s thesis, and methodologically identical to our CCF review-reliability work. The token-cost asymmetry (reviewer ≈ 5× writer) is a budgeting number for anyone planning agentic kernel-generation projects. Also directly useful for the user's CFD/AD interests: a working pattern for reverse-mode adjoints of Fortran solvers without hand-written checkpointing.

## References
- Paper: https://arxiv.org/abs/2612.26419
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.26419
- Related: explanation-nobody-reads-code-time-for-software-engineering, reference-ccfbench-llm-code-review-reliability
