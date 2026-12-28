---
title: 'Beyond target-score optimization: safety-gated recursive self-improvement
  of clinical AI agents'
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: arXiv
source_url: https://arxiv.org/abs/2612.41292
date: 2026-12-24
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# Beyond target-score optimization: safety-gated recursive self-improvement of clinical AI agents

## Overview

ClinEvolve studies recursive self-improvement when an agent can modify executable decision programs and the procedure used to repair them. A sandboxed meta-agent proposes changes, but each change must pass predefined safety gates on held-out patients. The central lesson is that a rising target score is not enough: an edit can repair one decision while breaking others.

## Problem Statement

Recursive self-improvement can accumulate patches without establishing that the editing process itself is reliable. In clinical decision-making, a correction to one case may introduce newly incorrect decisions elsewhere. Target-only optimization therefore hides both regressions and the difference between improving a task program and improving its repair procedure.

## Key Contribution

- Safety gates and a version archive constrain acceptance of evolved programs.
- The meta-agent can rewrite its own repair program rather than only repairing task programs.
- Lineage-guided search selects versions using descendants' gains rather than relying only on greedy target scores.
- Evaluation explicitly tests what edits break and whether the editing process transfers to fresh agents and withheld diseases.

## Technical Approach

Observed failures drive sandboxed repairs. Candidate changes are accepted only after prespecified safety gates are evaluated on held-out patients, and version history is retained for lineage-guided search. The evaluation also removes evolved task programs to test whether the modified repairer itself retains value.

## Results

- Across 2,400 patients with acute abdominal conditions, treatment-guideline errors fell from 32.6% to 23.3%.
- Newly incorrect decisions affected 10.1% of patients, close to the 9.7% rerun variability of an unchanged agent.
- Removing safety gates and the version archive produced larger target gains but nearly doubled the proportion of newly incorrect decisions.
- After evolved task programs were deleted, the self-modified repairer reduced errors in a fresh agent by 10.5 percentage points, compared with 7.3 for the original repairer; an advantage was also reported on a different model backbone.
- A repairer improved using feedback from 64 patients outperformed the original on diseases withheld from evolution. Lineage-guided search outperformed greedy search, and both repairers improved task success in an independent electronic-health-record environment.

## Relevance to Our Domain

The paper is relevant to agent security and self-improving systems because it makes safety gates, version lineage, and transfer tests part of the evaluation rather than treating recursive improvement as an unqualified gain. The clinical results are paper-reported experimental findings, not a clinical recommendation.

## References

- Paper: https://arxiv.org/abs/2612.41292
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.41292?fields=title,citationCount,year
