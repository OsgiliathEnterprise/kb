---
title: PostScore — Reference Rubric for Incident Postmortem Quality
diataxis: Explanation
domain: cloud-infrastructure
topic: incident-response
source: 'arXiv: PostScore: Measuring Incident Postmortem Quality and Its Relationship
  to Future Incident Rates (arXiv:2612.21360)'
source_url: https://arxiv.org/abs/2612.21360
date: 2026-12-16
keywords:
- knowledge-base
- incident-response
- cloud-infrastructure
- explanations
---
# PostScore: Reference Rubric for Incident Postmortem Quality

## Overview

PostScore (Pham, Ma, Bansal, Rajmohan, Dang, Zhang & Zhang — Microsoft Research, arXiv:2612.21360, Dec 2026; accepted at ICSE-SEIP 2027) is the first quality-assessment framework for incident postmortems, built on a decade of Microsoft incident records. It exists because field-completion metrics measure authoring convention, not analysis: learning content migrates freely across postmortem fields, and a filled-in field only proves *someone typed something*.

## Framework Specification

| Element | Specification |
|---|---|
| Pillars | **FACT** — Facts, Analysis, Clarity, Transfer |
| Dimensions | 13, anchored rubric (behaviorally anchored scale per dimension) |
| Scoring | One independent LLM judge call per dimension (no shared context between calls) |
| Sufficiency gate | Three-valued gate per dimension before scoring |
| Composite | Per-dimension scores reduced to a single PostScore composite |

## Validity Evidence

- **Stability**: composite Pearson r ≥ 0.85 across three LLM judge families; 7/13 dimensions reach good agreement.
- **Human alignment**: citations consistent with a human-curated dataset.
- **Bias resistance**: resists the order and length biases known to distort LLM judges.
- **Predictive validity**: within the same team, a one-step composite rise at quarter *q* is associated with a **34% lower incident rate at quarter q+1**; conventional proxies (field completion etc.) return null estimates on the same data.
- **Cross-org use**: on 300 public postmortems from 60 organizations, detects internal inconsistencies such as conflicting durations or conflicting root causes.

## How to Use This

- Do **not** key postmortem quality dashboards on field completion or text presence — the paper shows these track convention, not analysis quality.
- Score each of the 13 FACT dimensions independently (separate judge calls) and apply the sufficiency gate before reduction to a composite.
- Track the composite per team over quarters; the q→q+1 incident-rate association is the signal that justifies investing in postmortem quality itself.

## Relevance to Our Domain

Incident-response practice in the KB gains a measurable quality dimension: postmortems become an auditable artifact with a validated rubric, and LLM-as-judge becomes a defensible tool for SRE knowledge management when anchored and gated this way.

## References

- Paper: https://arxiv.org/abs/2612.21360
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.21360?fields=citationCount,year
