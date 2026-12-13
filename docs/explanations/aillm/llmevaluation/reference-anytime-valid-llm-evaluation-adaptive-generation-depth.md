---
title: "Anytime-Valid LLM Evaluation — Cost-Aware Adaptive Generation Depth"
diataxis: Reference
domain: ai-llm
topic: llm-evaluation
source: "arXiv"
source_url: "https://arxiv.org/abs/2612.17256"
arxiv_id: "2612.17256"
date: 2026-12-13
keywords:
- knowledge-base
- LLM Evaluation
- Sequential Testing
- Reference
visibility: public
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

- [SAGE Structured Attribute-Grounded Evaluation](explanation-sage-structured-attribute-grounded-evaluation.md)
- [LLM-as-a-Judge for Clinical Reasoning](explanation-llm-judge-clinical-reasoning-eval.md)
- [Uncertainty Quantification for LLMs](explanation-uncertainty-quantification-llm-sampling-regression.md)

## References

- Paper: https://arxiv.org/abs/2612.17256 (Tatiana Bielakova; 2026-12-10)
