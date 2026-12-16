---
title: Auditing SHAP and LIME Explanations for Network Intrusion Detection
diataxis: How-to Guide
domain: security-privacy
topic: detection
source: 'arXiv: Trustworthy or Illusory? A Reliability Audit of SHAP and LIME Explanations
  for Network Intrusion Detection (arXiv:2612.24426)'
source_url: https://arxiv.org/abs/2612.24426
date: 2026-12-16
keywords:
- knowledge-base
- detection
- security-privacy
- how-to
---
# Auditing SHAP and LIME Explanations for Network Intrusion Detection

## Overview
Post-hoc explainers (SHAP, LIME) are routinely shipped with ML-based intrusion detection systems to earn analyst trust — yet almost no deployment checks whether those explanations are *reliable*. This paper proposes a structured reliability audit for XAI outputs in NIDS and shows, across three intrusion-detection scenarios and several model classes, that explanation "trustworthiness" is highly sensitive to the choice of the explainer's reference (background) distribution and to perturbation design: the same prediction can receive plausible but contradictory feature attributions.

## Problem Statement
In high-stakes security operations, an analyst who sees a top-10 feature list treats it as a faithful account of model behavior. The paper asks: under what conditions are SHAP/LIME attributions stable and faithful enough to justify that trust — and how do you detect when they are illusory?

## How-to: Run a Reliability Audit on Your XAI-Based NIDS
The audit framework operationalizes four complementary checks; apply all of them before trusting explanations in SOC workflows:

1. **Reference-distribution sensitivity** — recompute attributions under multiple plausible background distributions (uniform, dataset-marginal, per-class conditional, zero-feature baseline). If feature rankings flip between references, the explanation is reference-constructed, not model-revealed.
2. **Perturbation robustness** — perturb or resample the input semantically (same flow, different port numbering; semantically equivalent packet layouts) and measure attribution drift. Stable explanations should be invariant to semantically irrelevant changes.
3. **Model-class control** — run the same audit across model families (tree ensembles vs. neural detectors). Agreement gaps expose whether attributions reflect the input or the surrogate approximation error of the explainer.
4. **Counterfactual consistency** — generate minimal adversarial-style feature changes predicted by the explanation to flip the class label, then test them on the *actual* model. Explanations that fail to predict their own counterfactuals are not faithful.

**Acceptance criteria**: treat an explanation pipeline as deployment-ready only if attribution rank correlation stays above a set threshold across reference choices and perturbations; otherwise fall back to model-level (not instance-level) interpretability or retrain the explainer configuration.

## Results
Across the three NIDS scenarios tested, naive defaults (single background, single explainer) produced materially contradictory attributions for identical predictions; the audit surfaced large instability zones that would silently mislead analysts. The authors distill practical guidance: pin and document the reference distribution, never compare SHAP and LIME outputs without an audit, and treat explanation stability as an SLO.

## Relevance to Our Domain
Our detection notes already cover LLM-assisted triage and reward-hacking evasion; this adds the complementary failure mode — the *explanation layer itself* can be attacked or simply wrong. Any IDS/IPS or LLM-triage pipeline that shows feature attributions to analysts should carry a reliability audit like this one. Cross-link: LLM hallucination in cyber threat intelligence and LLM-agent decision review notes.

## References
- Paper: https://arxiv.org/abs/2612.24426
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.24426
