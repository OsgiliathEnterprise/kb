---
title: Diagnosing State Validity in Agent-Generated Code
diataxis: Explanation
domain: software-development
topic: ai-assisted-development
source: 'arXiv: Diagnosing State Validity in Agent-Generated Code (arXiv:2612.05893)'
source_url: https://arxiv.org/abs/2612.05893
date: 2026-12-05
keywords:
- knowledge-base
- ai-assisted-development
- software-development
- explanations
---
# Diagnosing State Validity in Agent-Generated Code

## Overview

Fifteen programs written by coding agents for seven exact-optimization tasks. Every one passed every hidden test and received full verifier reward. Every one is wrong on some valid input. This paper (Kaushik, Feldstein, Pîrvu, Ray, Tsourides) establishes each error independently of the task's reference solution — via proof, exhaustive oracle, or simulator-checked permitted plan — and then asks *where* the failure lives: in how the program represents, updates, or retains its working state. The answer is a concrete taxonomy of state-validity defects that hidden test suites systematically miss.

## Problem Statement

In exact search and optimization, a program must decide which partial solutions to represent, update, and retain. A wrong decision can silently discard information needed to reach the optimum — while the program still passes every test it is shown, because the test inputs never exercise the discarded branch. This produces **false-positive verifier outcomes**: full reward for incorrect programs. The open question is whether these failures have a structural signature that evaluation could target.

## Key Contribution

- **15 verified counterexamples across 7 exact optimization tasks**, each error established independently (mathematical proof, exhaustive oracle, or a simulator derived from the task statement checking a permitted plan).
- **A state-validity defect taxonomy**: errors localized to representation, update, or retention decisions rather than to "the algorithm is wrong."
- **Evidence that hidden test suites are structurally blind** to these defects: some suites never reach the implicated decision; others reach it without exposing an incorrect answer.

## Technical Approach

The study proceeds in two phases. Phase 1 (establish correctness failure): for each agent-written program, construct an input on which it is wrong, and prove the ground truth by a method independent of the reference solution — so the claim "the program is wrong" does not depend on trusting the benchmark's own solver. Phase 2 (localize the defect): attempt targeted edits. If changing the implicated retention or transition decision restores the correct comparison value on the exposing input, the state defect is confirmed by intervention rather than just by inspection.

## Results

- **8 of 15 programs show a specific state defect**: in 6, changing the implicated retention/transition decision restores an independently established comparison value; in 2, merged or omitted histories are exhibited with no restoring edit found.
- **5 more** return correct answers when switched from an approximate fallback to their own exact branch — the error lies somewhere in the fallback, unlocalized.
- **1 fails** on an input that activates its fallback (no edit tested); **1 remains unlocalized**.
- **No single edit establishes global correctness** in any case.
- Test-suite analysis: some hidden suites never reached the implicated decisions; others reached them without producing an incorrect answer — i.e., passing is not evidence of state validity either way.

## Relevance to Our Domain

This is a sharp warning for how we evaluate coding agents (and how agent evals are generally built): **passing hidden tests measures output coverage, not state validity**. For exact/optimization-style tasks, the failure mode is information loss in working state that no sampled input happens to expose. Practical takeaways: (1) when benchmarking coding agents on search/DP/optimization tasks, include adversarial inputs constructed from the program's own state decisions, not just reference-solution comparisons; (2) "full verifier reward" should be read as "passed these tests," a materially weaker claim; (3) fallback/approximate branches deserve their own test coverage — 6 of 15 programs hide their errors there. The authors are careful to scope this as concrete false-positive outcomes, not prevalence estimates or training effects.

## References

- Paper: https://arxiv.org/abs/2612.05893
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.05893
- Related KB notes: `software-development/ai-assisted-development/` topic series (failure prediction confounds, evidence interpretation in coding agents)
