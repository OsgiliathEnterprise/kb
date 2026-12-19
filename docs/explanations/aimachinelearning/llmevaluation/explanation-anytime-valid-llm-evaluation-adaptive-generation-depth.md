---
title: Anytime-Valid LLM Evaluation — Cost-Aware Adaptive Generation Depth
diataxis: Explanation
domain: ai-machine-learning
topic: llm-evaluation
source: 'arXiv: Anytime-Valid LLM Evaluation — Cost-Aware Adaptive Generation Depth
  (arXiv:2612.17256)'
source_url: https://arxiv.org/abs/2612.17256
date: 2026-12-18
keywords:
- knowledge-base
- llm-evaluation
- ai-machine-learning
- explanations
---
# Anytime-Valid LLM Evaluation with Cost-Aware Adaptive Generation Depth

## Overview

A reference treatment of the **breadth–depth tradeoff** in LLM evaluation: when comparing two models by sampling multiple generations per task, how many tasks (breadth) versus how many samples per task (depth) should a fixed budget buy? The paper casts paired model comparison as a sequential test built on a **bounded task-level aGRAPA e-process**, lets generation depth be chosen predictably from already-completed tasks, and derives a cost-optimal, effect-aware depth rule. Practical payoff: data-driven depth policies nearly match the best fixed depth chosen with hindsight, while remaining anytime-valid (you may stop the test at any point without inflating false positives).

## Problem Statement

Repeated generations from the same task are correlated and therefore **not independent experimental units**. Treating them as such (a) misstates uncertainty — more generations reduce within-task noise but add no cross-task information, and (b) wastes budget when fixed-depth designs are tuned for the wrong effect size. Classical fixed-sample comparison also forbids early stopping, which is untenable when every token costs money.

## Framework Specification

| Component | Role |
|---|---|
| aGRAPA e-process (bounded, task-level) | Sequential test statistic over tasks; valid at any stopping time |
| Predictable generation depth | Depth for future tasks selected from statistics of completed tasks (no peeking bias) |
| Cost-optimal allocation rule | Relates classical optimal allocation to **local e-value growth** |
| Quadratic aGRAPA approximation | Yields an **effect-aware depth** formula — sample deeper only where the effect signal justifies it |
| Evaluation protocol | Discovery-set HumanEval comparisons (6), validated against best fixed depths |
| Reported gaps | ≤ 1.1 pp rejection probability, ≤ 1.5 pp budget vs. validation-best fixed depth |
| Length / submitted | 11 pages, 3 figures; 2026-12-10 |

## How To Use This Note

- Design A/B model comparisons: allocate budget adaptively — cheap shallow sampling across many tasks first, deepen only where the e-value growth indicates a resolvable effect.
- Replace bootstrap/fixed-n comparison scripts with an e-process when reviewers or release gates need anytime-valid stopping.
- Remember the unit-of-analysis rule: **task is the experimental unit, generation is a nuisance sample.**

## Related Notes

- SAGE Structured Attribute-Grounded Evaluation
- LLM-as-a-Judge for Clinical Reasoning
- Uncertainty Quantification for LLMs

## Related Work in This Space (retrieved 2026-12-18)

A quick sweep of the emerging "anytime-valid LLM evaluation" literature shows this paper is part of a fast-growing cluster applying e-values/e-processes (Shafer-style sequential inference, which retains validity at any stopping time) to LLM workflows:

- **Pith — "Efficient Sequential Evaluation of Large Language Models"**: constructs anytime-valid confidence sequences for an LLM's benchmark accuracy (RIPR-based), attacking the same fixed-n waste in benchmark evaluation.
- **Sequential-EDFL (Empirical Dynamic Formal Lift)**: applies anytime-valid sequential testing to *generation stopping* — "answer sufficiency certificates" that decide when a generation is done, the per-query analogue of this paper's per-task depth choice.
- **E-valuator — "Reliable Agent Verifiers with Sequential Hypothesis Testing"**: uses e-values for agent-output verification, giving anytime validity over a potentially infinite sequence of verifier tests.
- **Deadline-Valid Replay — "Anytime-Valid Testing for LLM Inference"**: another e-process-based sequential hypothesis test for inference-time regressions.
- **TMLS.NYC, "Sequential Testing for LLM Eval Regression Gates"**: practitioner framing — the anytime-valid interval "is not a loose safety fallback; it is within a slowly growing factor of" fixed-sample power, which is the practical argument for adopting e-process gates in CI.

Together these support the paper's two design bets: (1) the task (not the generation) is the experimental unit, and (2) e-process statistics let release gates stop early without inflating false positives.

## References

- Paper: https://arxiv.org/abs/2612.17256 (Tatiana Bielakova; 2026-12-10)
