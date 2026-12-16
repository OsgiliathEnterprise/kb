---
title: PostScore — Reference Rubric for Incident Postmortem Quality
diataxis: Explanation
domain: cloud-infrastructure
topic: incident-response
source: 'arXiv: PostScore: Measuring Incident Postmortem Quality and Its Relationship
  to Future Incident Rates (arXiv:2612.21360)'
source_url: https://arxiv.org/abs/2612.21360
date: 2026-12-16T11:00+01:00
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

## The 13 FACT Dimensions (enriched 2026-12-16, paper §IV-A)

- **Facts**: D1 Evidence citation (named, retrievable data sources) · D2 Impact quantification (scoped, measured, time-bounded) · D3 Detection narrative (who/what surfaced it, undetected duration) · D4 Timeline completeness (timestamped lifecycle phases).
- **Analysis**: D5 Analysis depth (symptom → root cause → counterfactual prevention) · D6 Root cause specificity (concrete fault mechanism, not a category) · D7 Root cause type (documented category) · D8 Mitigation reasoning (how the fix resolves it, named artifact e.g. PR/deploy id).
- **Clarity**: D9 Structure · D10 Terminology · D11 Consistency (narrative vs. structured fields).
- **Transfer**: D12 Ownership attribution (fault owner, responder, follow-up owner) · D13 Action items (owner + completion criterion + change-artifact link).

D1, D5, D9–D13 generalize to any written failure analysis (incl. retrospectives); D2–D4, D6–D8 assume an operational incident.

**Sufficiency gate semantics**: each judge call emits (score 1–5, sufficiency state, justification, verbatim cited spans). The gate overrides the raw score: `sufficient` → score as-is; `silent` (dimension unaddressed) → floor to 1; `acknowledged` (information honestly disclosed as missing, with tracked follow-up) → a calibrated value the adopter sets (managers may score it high to reward candor; benchmark builders floor it). This prevents penalizing candor and rewarding silence.

**Composite**: weighted reduction of gated scores; the paper's default is the **uniform mean of D1 + D5 + D6** (the analytical-substance dimensions). Cost: 13 independent LLM calls per postmortem.

## Judge Reliability Nuances (§VI-B)

Judges tested: gpt-5, xAI Grok-4, DeepSeek-R1 (three independent vendors approved for Microsoft internal incident data).

- Strongest agreement: D4 Timeline (κ 0.89) and D13 Action items (κ 0.95); composite-dimension κ 0.71–0.76.
- Moderate: D2 Impact, D7 Root cause type, D12 Ownership (κ 0.44–0.55).
- **Clarity dimensions D9–D11 are judge-dependent (κ 0.11–0.27) → treat as advisory only.**
- Beware the high-agreement-low-κ paradox: e.g. D10 judges land within one point on 87% of incidents yet κ = 0.17 (score concentration; DeepSeek assigned one score to 89% of incidents).

## How to Use This

- Do **not** key postmortem quality dashboards on field completion or text presence — the paper shows these track convention, not analysis quality.
- Score each of the 13 FACT dimensions independently (separate judge calls) and apply the sufficiency gate before reduction to a composite.
- Track the composite per team over quarters; the q→q+1 incident-rate association is the signal that justifies investing in postmortem quality itself.

## Relevance to Our Domain

Incident-response practice in the KB gains a measurable quality dimension: postmortems become an auditable artifact with a validated rubric, and LLM-as-judge becomes a defensible tool for SRE knowledge management when anchored and gated this way.

## References

- Paper: https://arxiv.org/abs/2612.21360
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.21360?fields=citationCount,year
