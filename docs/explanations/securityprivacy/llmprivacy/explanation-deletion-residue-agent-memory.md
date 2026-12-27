---
title: Decomposing the Residue of Deletion Requests in Agent Memory
diataxis: Explanation
domain: security-privacy
topic: llm-privacy
source: arXiv (2612.41075)
source_url: https://arxiv.org/abs/2612.41075
date: '2026-12-24'
keywords:
- knowledge-base
- llm-privacy
- security-privacy
- explanations
---
# Decomposing the Residue of Deletion Requests in Agent Memory

## Overview
The Remnant audit studies whether deleting one item from an agent's long-term memory actually makes the associated fact unrecoverable. It separates residue into three mechanisms: copied records, lineage through derived items, and inferential residue supported by other retained entries. The study shows that a complete dependency cascade is not always enough when independent evidence remains in memory.

## Problem Statement
Memory systems rewrite user facts into summaries, entity indexes, and inferred conclusions. A deletion request therefore raises two distinct questions: which dependent items must be removed, and which retained items can independently support the same fact? Existing audits often fix that independent support in advance, making it harder to isolate what a dependency cascade can and cannot remove.

## Key Contribution
- A controlled audit sets the independent support of each deleted fact by design and compares deletion policies that differ only in which items they touch.
- Residue is decomposed into copy, lineage, and inferential residue, with recovery measured against full and empty stores.
- The evaluation uses 200 fictional users and one 27B-parameter open-weight model, allowing recovery behavior to be tested without relying on real personal data.

## Technical Approach
The audit applies a complete cascade, then introduces a single retained entry that independently identifies a landmark and, by construction, nearly identifies the user's city. It also tests whether recomputing summaries or asking an LLM one yes-or-no question per retained item reduces recovery.

## Results
- A complete cascade removes every copied item; when there is no independent support, the deleted value is not recovered.
- With one retained landmark entry, a reader instructed to give its best guess recovers the deleted city in 98.5% of requests.
- Recomputed summaries sometimes write the city back into memory.
- The per-item yes-or-no LLM audit does not reduce city recovery.

## Relevance to Our Domain
Deletion in agent memory must be evaluated as a recoverability property, not merely as removal of a record and its direct dependencies. Independent retained evidence and inferential reconstruction can defeat an otherwise complete cascade, so privacy notes should distinguish dependency tracking from semantic residue.

## References
- Paper: https://arxiv.org/abs/2612.41075
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.41075?fields=title,citationCount,year (citation check unavailable during this run)
