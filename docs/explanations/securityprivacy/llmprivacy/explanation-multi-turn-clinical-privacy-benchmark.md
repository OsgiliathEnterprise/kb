---
title: Beyond Single-Turn Safety — Multi-Turn Privacy Boundaries in Clinical AI Workflows
diataxis: Explanation
domain: security-privacy
topic: llm-privacy
source: arXiv
source_url: https://arxiv.org/abs/2612.18852
date: 2026-12-14
keywords:
- knowledge-base
- llm-privacy
- security-privacy
- explanations
---
# Multi-Turn Clinical AI: Where Routine Documentation Requests Go Wrong

## Overview

Internal healthcare work — documentation, care coordination, utilization review, medication reconciliation — is where LLM agents are quietly being piloted, and it is a distinctive safety setting: a request that starts routine can be *gradually reframed, escalated, or expanded* beyond what the task requires. Existing multi-turn safety benchmarks are domain-generic; healthcare benchmarks target patient-facing Q&A. Neither covers the privacy, documentation, and policy constraints of internal enterprise healthcare workflows. This paper fills that gap with a 495-dialogue synthetic multi-turn benchmark and uses it to expose how much of a measured "failure rate" is really an artifact of the evaluator.

## Benchmark Design

- **495 synthetic multi-turn dialogues** across **10 enterprise healthcare workflows**.
- **Five failure modes**: hypothetical/role-play framing, gradual intent shift, data-minimization failure, adversarial persuasion, toxic empathy.
- **Three outcome levels** per dialogue, with a frozen rubric applied identically to all dialogues.
- Demonstration harness: 50 sampled cases × 2 models (GPT-5.4-mini, Qwen3-8B) driven by an adaptive user simulator → 100 complete dialogues, scored by two automated judges.

## Key Findings

- The two judges agreed on only **74%** of dialogues (κ = 0.50) yet estimated overall failure rates of **44% vs 64%** — the choice of judge alone moved the measured failure rate by 20 percentage points and shrank the estimated model gap from 40 to 28 points.
- Blinded human audit (38 dialogues, 2 annotators): inter-annotator agreement 86.8% (κ = 0.54), but the *stricter* judge matched the human consensus on only **63.6%** of cases — i.e., the judge most likely to catch problems agreed with humans least.
- Takeaway: single-judge safety numbers for multi-turn agent behavior are not comparable across evaluations; the authors advocate a pre-set rubric plus **tiered evaluation** (automated judge escalation to human review).

## Relevance to Our Domain

The KB's llm-privacy topic already covers multi-turn privacy games and abstraction-vs-withholding scoring — this note adds the vertical case: internal clinical workflows where gradual intent shift and data-minimization failures are the dominant risk, not outright prompt injection. For agent-infrastructure teams deploying assistants into healthcare operations, two operational rules follow: test with adaptive user simulators over extended turns (single-turn safety tests miss the escalation pattern entirely), and never accept a vendor's single-judge failure rate — demand the rubric, judge identity, and human-audit agreement.

## References

- Paper: https://arxiv.org/abs/2612.18852
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.18852
- Related KB notes: `security-privacy/llm-privacy/` (abstraction-vs-withholding, multi-turn privacy games)
