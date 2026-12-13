---
title: 'KernelSleuth: A Typestate-Guided Agent with Multi-Dimensional Kernel Knowledge
  for Cost-Effective Bug Detection'
diataxis: How-to Guide
domain: security-privacy
topic: detection
source: 'arXiv: KernelSleuth: A Typestate-Guided Agent with Multi-Dimensional Kernel
  Knowledge (arXiv:2612.12419)'
source_url: https://arxiv.org/abs/2612.12419
date: 2026-12-10
keywords:
- knowledge-base
- detection
- security-privacy
- how-to
---
# KernelSleuth: A Typestate-Guided Agent with Multi-Dimensional Kernel Knowledge for Cost-Effective Bug Detection

## Overview

KernelSleuth is a bug-detection pipeline for the Linux kernel that combines classic program analysis with an LLM verification agent, and demonstrates that whole-kernel LLM-assisted bug hunting is now economically feasible: full-Linux analysis cost **≈ $32 in API calls** (powered by DeepSeek-V4.1-Flash), surfacing 109 candidate issues of which **80 were confirmed real** (26.6% false-positive rate), with **8 already assigned CVEs**. It is a practical recipe for the classic dilemma: static analysis scales but floods you with false positives; LLM agents understand semantics but blow up on cost and irrelevant context.

## Problem Statement

- Traditional static analysis (Smatch, Syzkaller-style checkers) covers the whole kernel but cannot capture kernel-specific semantics (initialisation contracts, refcount discipline), producing massive false positives.
- Naively pointing an LLM agent at the kernel is expensive and forces it through huge amounts of irrelevant context per report.
- The fix: **don't ask the LLM to find bugs — ask it only to verify a narrowed, evidence-backed report set.**

## Procedure (the KernelSleuth pipeline)

1. **Build multi-dimensional kernel knowledge.** Harvest information from four sources per subsystem: source code, comments, documentation, and build information. This encodes the kernel-specific semantics static analysers miss.
2. **Run alias-aware typestate analysis** over the target bug classes (the paper uses null-pointer dereference, use-before-initialization, use-after-free). Typestate tracking (uninitialized → initialized → freed, with aliasing) flags protocol violations and, crucially, *narrows the verification space* to a small candidate set.
3. **Agent verification pass.** An LLM agent verifies each candidate report against the constructed knowledge, using precise evidence rather than raw code dumps. Reports that cannot be substantiated with evidence from the knowledge base are discarded as false positives.
4. **Triage and disclose.** Confirmed reports go through developer confirmation (all previously-unknown findings in the paper were reported upstream; 22 of 26 were confirmed by developers).

## Key Contribution

- Architecture that **delegates detection to cheap, scalable typestate analysis and precision to the expensive LLM**, minimising tokens per verified report.
- Alias-awareness in the typestate stage to keep the candidate set both small and sound-enough.
- End-to-end economics at production-OS scale: ~$32 for the full kernel — two to three orders of magnitude below what an LLM-only sweep would cost.

## Results

- Linux 6.16, three bug classes: **109 potential issues → 80 confirmed real bugs** (26.6% FP rate).
- Of the 80: **54 already fixed** in later kernels (validating the detectors), **26 previously unknown** — reported upstream, **22 developer-confirmed**, **8 with CVEs**.
- Cost: ~$32 API spend for whole-kernel analysis.

## Relevance to Our Domain

This is the strongest evidence yet for the "cheap static front-end + LLM verifier back-end" pattern in DevSecOps vulnerability management — directly applicable to our own CI scanning posture (compare the CodeQL taint-robustness note in this topic: symbolic engines produce findings an LLM can then semantically adjudicate). The pipeline is also a blueprint for auditing any large C codebase with strong invariants (drivers, eBPF, kernel-adjacent infra).

## References

- Paper: https://arxiv.org/abs/2612.12419 — Tuo Li, Shi-Min Hu; submitted 8 Dec 2026 (cs.OS, cs.SE)
- Related notes: `explanation-codeql-taint-robustness-natural-rewrites.md` (this topic); SysAudit note in `software-development/ai-assisted-development/` (execution-grounded verification of agent claims)
