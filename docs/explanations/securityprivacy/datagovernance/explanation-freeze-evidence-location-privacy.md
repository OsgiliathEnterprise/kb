---
title: 'Freeze the Evidence: Bounding Sensitive-Record Exposure in Context-Dependent
  Release of Mobile Location Data'
diataxis: Explanation
domain: security-privacy
topic: data-governance
source: arXiv (2612.40818)
source_url: https://arxiv.org/abs/2612.40818
date: 2026-12-24
keywords:
- knowledge-base
- data-governance
- security-privacy
- explanations
---
# Freeze the Evidence: Bounding Sensitive-Record Exposure in Context-Dependent Release of Mobile Location Data

## Overview
CPS-Edge is a context-dependent data-release mechanism for mobile location histories. It stores a calibrated set of plausible contexts with each record and releases the record only when every feasible context permits access.

## Problem Statement
Repeated requests can reveal sensitive records indirectly, even when each individual request appears permissible. The paper considers one inferred attribute and an unconditional prohibition on disclosure of records made at home, and asks how to bound exposure under changing context information.

## Key Contribution
- Per-record storage of plausible contexts and a conservative release rule based on all feasible contexts.
- A proof for the full-mediation, truthful-source case: an at-home record can be disclosed without consent only if its original context set excluded home.
- Adaptive conformal inference to bound disclosure errors under arbitrary distribution shifts, given a limit on misses awaiting correct feedback.
- Replay evaluation on ExtraSensory traces and a workload with limited labels and feedback.

## Technical Approach
The release rule freezes the evidence needed for a conservative decision instead of relying on a point prediction or a request-time context alone. Adaptive conformal inference supplies a feedback-bounding mechanism when distribution shifts occur.

## Results
- Across 34 replayed ExtraSensory traces, requests targeted using reference labels exposed **58 records labelled at home** with frozen evidence; point predictions exposed **416** when applied per record and **543** when the entire interval used request-time context.
- In another workload, selected post-hoc recalibration reduced exposure from **52 records to 20**, but exposed three outside the original error set.
- With 10% of labels, two daily prompts and a digest, enforcing the feedback limit reduced the share of permitted records returned within five minutes by **46.5–52.2 percentage points** across ten runs; readers received **87.1–92.1%** by the end.

## Relevance to Our Domain
This belongs to data governance and privacy mediation rather than LLM security specifically. It provides a formal release condition and an adaptive error bound for context-dependent access to sensitive location records.

## References
- Paper: https://arxiv.org/abs/2612.40818
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.40818?fields=title,citationCount,year (citationCount=0 at lookup)
