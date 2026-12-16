---
title: Correcting LLM-as-a-Judge Metrics for Assurance — From Judge Scores to Assurance
  Evidence
diataxis: How-to Guide
domain: ai-machine-learning
topic: llm-evaluation
source: 'arXiv: From Judge Scores to Assurance Evidence: Correcting and Reporting
  LLM-as-a-Judge Metrics (arXiv:2612.25066)'
source_url: https://arxiv.org/abs/2612.25066
date: 2026-12-16
keywords:
- knowledge-base
- llm-evaluation
- ai-machine-learning
- how-to
---
# Correcting LLM-as-a-Judge Metrics for Assurance — From Judge Scores to Assurance Evidence

## Overview
When an LLM judge grades your AI system and you report its pass rate with a confidence interval, you are implicitly asserting the judge is perfect. This paper restates a known statistical correction for judge error, shows it can flip results across deployment thresholds and widen confidence intervals ~6×, audits seven published judge-based evaluations (most omit the data needed to reproduce the correction), and proposes a six-element minimum reporting standard.

## Problem Statement
Third-party AI assurance increasingly rests on LLM-as-a-judge evaluations. Raw judge pass rates are biased estimators of true system performance — the bias direction is unknown without calibration — and standard CIs ignore uncertainty in the judge's own error rates, which dominate when calibration data are scarce. Published metrics are therefore "evidence about the judge as much as about the system."

## How-To: Report Judge-Based Metrics Defensibly
1. **Calibrate the judge against human labels.** Build a calibration set with per-class ground truth; measure the judge's false-positive rate (FP_j) and false-negative rate (FN_j) per class — not just overall agreement.
2. **Apply the bias correction** to the raw pass rate p̂: the corrected estimate is p̂′ = (p̂ + FN_j − 1) / (1 − FP_j − FN_j) (Rogan–Gladen-style inversion of the judge's confusion matrix). Do not report p̂ as the system's pass rate.
3. **Propagate judge uncertainty into the interval.** Use a bootstrap or hierarchical interval that includes sampling error in FP_j/FN_j — the paper's worked example widens the CI nearly sixfold relative to the judge-as-truth interval.
4. **Report per-class judge error rates alongside every headline number.** Without them, the correction is unreproducible: the paper reanalyzes JailbreakBench and shows the judge-reported 34.0% GPT-4 attack-success rate corrects to 27.0% (95% CI 15.1–39.0%), while the uncorrected overall-agreement-only reporting would have been consistent with anything from 22.6% to 45.6%.
5. **Adopt the six-element minimum reporting standard** proposed by the authors: (i) calibration set size and provenance, (ii) per-class judge FP/FN with uncertainty, (iii) corrected point estimate, (iv) interval including calibration uncertainty, (v) human-label agreement protocol, (vi) statement of which conclusions the corrected metric does/doesn't support.
6. **Gate assurance decisions on corrected metrics.** Treat uncorrected judge scores as insufficient evidence for deployment-threshold or regulatory conclusions; in the worked example, the correction alone moves the result across the deployment threshold.

## Pitfalls & Caveats
- Overall agreement ≠ usable calibration: two judges with identical agreement can imply wildly different corrected values.
- Small calibration sets make judge-error uncertainty the dominant term — widen or refuse the claim rather than report a false-precision CI.
- The correction assumes judge errors are class-conditional and independent of the system under test; verify this holds on your data before relying on it.

## Relevance to Our Domain
Every evaluation note in this KB that relies on LLM judges (rubric sensitivity, proof-carrying claims, anytime-valid evaluation, coding-agent benchmarks) should treat raw judge pass rates as uncorrected evidence. This note is the procedure to follow whenever a judge number feeds a go/no-go decision — CI gates, model selection, or published benchmarks.

## References
- Paper: https://arxiv.org/abs/2612.25066
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.25066
- Related: Rogan–Gladen estimator, JailbreakBench, KB notes on rubric-as-a-variable judge reliability and anytime-valid LLM evaluation
