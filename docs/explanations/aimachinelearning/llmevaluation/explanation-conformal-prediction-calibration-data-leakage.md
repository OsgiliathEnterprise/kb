---
title: Conformal Prediction Under Calibration Data Leakage — When Calibration Sets
  Have Already Been Trained On
diataxis: Explanation
domain: ai-machine-learning
topic: llm-evaluation
source: 'arXiv: Conformal Prediction Under Calibration Data Leakage in Language Models
  (arXiv:2612.27189)'
source_url: https://arxiv.org/abs/2612.27189
date: 2026-12-17
keywords:
- knowledge-base
- llm-evaluation
- ai-machine-learning
- explanations
---
# Conformal Prediction Under Calibration Data Leakage

## Overview

Conformal prediction (CP) is the go-to recipe for giving LLM answers statistically guaranteed prediction sets: calibrate nonconformity scores on held-out examples, and coverage holds at the nominal level (e.g., 90%). The guarantee rests on **exchangeability** between calibration and test data — an assumption quietly destroyed when the fine-tuning process has already *seen* the calibration examples. This paper measures exactly how bad the damage is, with a clean controlled design: same trained model, same test questions, only the calibration pool's exposure varied.

## Problem Statement

In practice, calibration pools are often drawn from the same benchmark corpora used for fine-tuning (or scraped from the web where contamination lurks). Does CP coverage survive such **calibration data leakage**? Prior literature treats contamination as a training-time concern; this work shows it is equally a *deployment-time uncertainty-quantification* concern.

## Experimental Setup & Headline Numbers

- **Scale**: 48 fine-tuned checkpoints across 8 model–benchmark settings.
- **Reference case** (Qwen2.5-1.5B, three MMLU splits, 90% nominal coverage target):
  - Two epochs of answer-letter supervision on calibration examples collapses empirical coverage from **90.0% (reserved) → 59.1% (exposed)**.
  - Mean prediction-set size shrinks from **2.28 → 0.98 options** — and **8.2% of prediction sets are empty**, meaning the guarantee is not just loose, it's vacuous: the "90% coverage" set frequently excludes the correct answer.
  - Even **50% exposure** degrades coverage to 81.1% on average.
- Degradation magnitude varies with model, supervision strategy, nonconformity score, and random seed — there is no universal correction factor.
- **Mitigation probe**: a cumulative nonconformity score lifts exposed coverage to 85.3% (at the price of larger sets, mean size 2.54). Pre-exposure checkpoints can help estimate replacement calibration thresholds.
- **Diagnostic failure**: text-based membership-inference scores often *cannot detect* which calibration examples were exposed — so you cannot simply audit your way out.
- An observational DBpedia-14 study shows how hard it is to attribute observed undercoverage to historical exposure in the wild.

## Interpretation

Exposure makes the model memorize the calibration answers, so nonconformity scores on those examples become artificially small; the calibration quantile is therefore set too low, and sets shrink below honest size. The failure mode is **silent and anti-conservative** — undercoverage disguised as tighter, more confident prediction sets.

## Practical Guidance

1. **Treat calibration-set provenance as a first-class artifact** of any CP-based uncertainty system: version it, record its overlap with fine-tuning data, and keep it quarantined from training.
2. If exposure is suspected, shrinking prediction sets should be treated as a red flag, not an improvement.
3. Membership-inference auditing is not a reliable escape hatch; prefer *pre-exposure checkpoints* or freshly sourced calibration pools.
4. For eval pipelines: report CP coverage *and* set-size distributions; empty-set rates expose vacuous guarantees that headline coverage averages can hide.

## References

- Paper: https://arxiv.org/abs/2612.27189 (cs.CL / stat.ML, 25 pages)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.27189 (too recent for citation data)
- Related: [[explanation-anytime-valid-llm-evaluation-adaptive-generation-depth]], [[explanation-mismeasure-of-toxicity-score-reproducibility]], [[explanation-rubric-as-a-variable-judge-reliability]]
