---
title: 'AETHON: Deterministic Pre-Inference Defense for LLM Prompt Injection — Guardrail
  Evaluation Limits Under Distribution Shift'
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: AETHON: Deterministic Pre-Inference Defense for LLM Prompt Injection
  — Guardrail (arXiv:2612.02318)'
source_url: https://arxiv.org/abs/2612.02318
date: 2026-12-02
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# AETHON: Deterministic Pre-Inference Defense for LLM Prompt Injection — Guardrail Evaluation Limits Under Distribution Shift

## Overview

AETHON is a deterministic, model-agnostic pre-inference middleware for prompt injection defense, combining rule-based detection with a calibrated TF-IDF/logistic-regression classifier. Its main value in this paper is methodological: by re-analyzing an existing experimental evaluation (no new model runs), it demonstrates that conventional guardrail evaluation — which reports in-domain detection accuracy — systematically overstates real-world reliability, because performance collapses under distribution shift and false-positive rates become operationally unacceptable.

## Problem Statement

Pre-inference defenses are the lightweight way to mitigate prompt injection in LLM applications, but their practical reliability depends on two things: detecting adversarial inputs *and* preserving legitimate requests across heterogeneous data distributions. Standard evaluations report AUROC/accuracy on validation data drawn from the same distribution as training, which says little about behavior on new benign traffic or new attack styles.

## Key Contribution

- A deterministic pre-inference middleware (rule layer + calibrated TF-IDF/logistic-regression classifier) that is fast, auditable, and model-agnostic — no LLM in the detection path.
- An extended analysis of a previously reported evaluation: 546 training prompts, 116 calibration prompts, and 7,064 external observations across four benchmarks — all without new model inference or experimental runs.
- A demonstration that **in-domain metrics are not transferable**: AUROC of 0.9515 on validation data degrades to a macro AUROC of 0.5500 on external data under distribution shift.
- Methodological distinctions the analysis makes explicit: dataset-macro vs pooled evaluation, per-layer contribution of detection components, and threshold-transfer failure.

## Technical Approach

The middleware runs before any LLM call. A heuristic rule layer screens obvious injection patterns; a supervised TF-IDF/logistic-regression classifier (calibrated on held-out prompts) handles the rest. Determinism is the point: identical input always yields the same verdict, which makes the guardrail auditable and testable in CI — unlike LLM-based judges whose own behavior drifts.

## Results (reference figures)

| Metric | Value |
|--------|-------|
| Validation AUROC (in-domain) | 0.9515 |
| External macro AUROC (distribution shift) | 0.5500 |
| Dataset-macro TPR at chosen threshold | 0.8098 |
| False positive rate at chosen threshold | 0.6924 |
| Benign NotInject prompts wrongly rejected | 69.9% |
| Incremental detections from heuristic layer | None beyond the supervised classifier |

## Relevance to Our Domain

This is a cautionary reference for anyone deploying prompt-injection guardrails (see the KB's AEGIS proxy, PIAtlas, and CapLite notes): a 0.69 FPR means rejecting roughly seven of ten legitimate requests — no production system can absorb that. The paper's practical implications are about calibration governance, false-positive control, and reproducible security assessment: deployment readiness cannot be inferred from computational efficiency or in-domain detection performance alone. Accepted at BTSym 2026; code at https://github.com/leobrusc/aethon_repo

## References

- Paper: https://arxiv.org/abs/2612.02318
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.02318
- Authors: Leonardo Bruscagini de Lima et al. (published 2026-12-01)
