---
title: 'Building a Fairness Evaluation Pipeline with Fairlearn: Metrics, Mitigation,
  and a CI Gate'
diataxis: Tutorial
domain: ai-machine-learning
topic: ml-ops
source: DZone AI/ML
source_url: https://dzone.com/articles/fairness-evaluation-pipeline
date: 2026-12-15
keywords:
- knowledge-base
- ml-ops
- ai-machine-learning
- tutorials
---
# Building a Fairness Evaluation Pipeline with Fairlearn: Metrics, Mitigation, and a CI Gate

A credit model scoring **70.1% overall accuracy** approved qualified Group B applicants at nearly **3× the miss rate** of Group A and failed the four-fifths rule — invisible in the headline metric. This tutorial builds the pipeline that catches that automatically: disaggregated metrics, mitigation experiments, and a blocking pytest gate in CI, on synthetic data so every number is reproducible.

![Fairness evaluation pipeline stages](fairness-pipeline-stages.svg)

## Pick the fairness definition first — and write the choice down

Several standard definitions are **mathematically incompatible** when base rates differ between groups, so choosing one is an engineering decision about which harm you prevent:

| Metric | Question | Group-gap formula | Use when | Convention threshold |
| --- | --- | --- | --- | --- |
| Demographic parity difference | Same positive-outcome rates? | max − min of P(ŷ=1 \| group) | access to opportunity (ads, outreach) | ≤ 0.10 |
| Disparate impact ratio | Lowest selection rate ≥ 80% of highest? | min ÷ max selection rate | US hiring/lending ("four-fifths rule") | ≥ 0.80 |
| Equal opportunity difference | Qualified approved equally? | gap in TPR | missed-qualified is the harm (credit, hiring) | ≤ 0.05 |
| Equalized odds difference | Both error types balanced? | max(TPR gap, FPR gap) | both errors harmful (fraud, risk) | ≤ 0.05 |
| Predictive parity | Positive prediction means the same? | gap in precision | humans act on scores directly | ≤ 0.05 |

Agree thresholds with legal/risk/product **before** looking at results. The credit model gates on equalized odds (both wrong-decision types cost someone) and reports disparate impact (the regulator's number).

## Setup and the biased synthetic dataset

```bash
pip install fairlearn scikit-learn pandas numpy
```

20,000 synthetic loan applications; group B is 30%, with lower average income/tenure and **15% of its true repayers recorded as defaults** (simulating historical label bias). A `zip_risk` feature never names the group but correlates strongly with it — a deliberate proxy to test the "just drop the sensitive column" fallacy. Sensitive attribute travels *next to* the data, never into the model. Baseline: `GradientBoostingClassifier` from scikit-learn.

## Pipeline architecture

Six stages, one gate, two feedback loops:

1. **Data + sensitive attribute** (stored separately from features)
2. **Train** candidate model
3. **Disaggregated evaluation** — every metric sliced by group, with group sizes reported
4. **Gate** — compare gaps to committed thresholds; fail ⇒ route to mitigation
5. **Mitigation** — retry; record the accuracy cost of whatever closes the gap
6. **Ship + production monitoring** — selection rates daily, error rates when labels mature; fresh predictions feed the *same* evaluation code back in

## What the three mitigations showed (real before/after)

- **Single global threshold move**: did **not** fix equalized odds — moving one cut-point trades group-wise FPR against TPR without closing both gaps.
- **Dropping the proxy feature (`zip_risk`)**: also failed — the model re-learned group-correlated structure from income/tenure. Proxy removal is not mitigation.
- **Targeted post-processing (group-aware threshold adjustment)**: closed the equalized-odds gap to **under one point for a 1.5-point accuracy cost**. A concrete, recorded trade — which is exactly what the gate should surface.

## The CI gate and checklist

Wrap the evaluation in pytest so fairness blocks merges like latency budgets do (assert group gaps under committed thresholds; fail the build on regression). Final checklist from the article:

- Sensitive attributes identified, stored separately from model features
- Primary fairness metric and thresholds agreed and **committed to the repo**
- Disaggregated metrics reported for every release, with group sizes
- At least one mitigation tried, its accuracy cost recorded
- Fairness tests in CI, blocking merges on failure
- Production monitoring: selection rates daily, error rates when labels mature
- A named human owner for fairness incidents

**Swap in your own data**: replace `make_data()` with your loader — the full script is self-contained.

## References

- Original tutorial: [Beyond Accuracy: Building a Fairness Evaluation Pipeline](https://dzone.com/articles/fairness-evaluation-pipeline)
- [Fairlearn documentation](https://fairlearn.org/)
- Hardt, Price, Srebro, *Equality of Opportunity in Supervised Learning* (NeurIPS 2016)
- Agarwal et al., *A Reductions Approach to Fair Classification* (ICML 2018)
