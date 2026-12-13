---
title: A Traceable, Machine-Checkable RACI Matrix for the Lifecycle of Predictive,
  Generative and Agentic AI Systems
diataxis: Explanation
domain: ai-machine-learning
topic: agent-architecture
source: 'arXiv: A Traceable, Machine-Checkable RACI Matrix for the Lifecycle of Predictive,
  (arXiv:2612.05774)'
source_url: https://arxiv.org/abs/2612.05774
date: 2026-12-03
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- explanations
---
# Traceable, Machine-Checkable RACI Matrix for Predictive, Generative & Agentic AI — Reference

## Publication
- arXiv:2612.05774 \[cs.AI, cs.CR\], submitted 2026-12-03, by Hernan Huwyler; 32 pages, 1 figure, 1 table. Journal reference: Open Research Europe (ORE, 2026). Workbook + validator openly archived on Zenodo: DOI 10.5281/zenodo.24785894.

## Purpose
An openly archived Excel workbook + validator that assigns **one Responsible role and a distinct Accountable role to every activity** across the AI system lifecycle. The motivating test: *"Before an AI agent acts, name the person who can stop it. If the answer is a committee, a shared inbox, or 'the business', accountability is not clearly assigned."*

## Structure (specification)
| Element | Value |
|---|---|
| Company-wide governance responsibilities | 27 |
| Project/process-specific activities | 158 |
| Lifecycle stages | 10 (business case → retirement) |
| Roles | 18 |
| Assignment rule | 1 Responsible + a *different* Accountable per activity |
| System-type flags | Yes/Conditional flags for predictive, generative, agentic per activity (single inventory; flags support review, are **not** validated type-specific inventories) |
| Structural rules | 5 checks: assignment completeness + separation of assurance from delivery |
| ISO/IEC 42001 crosswalk | each of 38 in-scope Annex A controls → ≥1 matrix record |

## Known Gaps the Authors Flag Explicitly
- Does **not** fully specify: prompt/output-safety governance, tool authorization, bounded agent actions, agent-specific **stop and rollback** duties.
- Passing the 5 structural rules proves structural consistency only — not actual authority, audit independence, or compliance.
- The ISO 42001 crosswalk is a starting map, not proof of control effectiveness.
- Naming an owner does not create authority; the matrix exists to expose that gap *before* a system acts.

## How to Use
1. Filter/adapt the released matrix to your org (workbook + validator are openly archived).
2. Re-run the validator after any local adaptation.
3. Test each Accountable assignment against actual org charters: who can **approve, escalate, or stop** the work?

## Relevance
Concrete, checkable artifact for our agent-infrastructure governance coverage: the missing pieces it admits (tool authorization, bounded actions, stop/rollback ownership) map exactly onto the controls our agent-architecture notes treat as technical concerns — this is the accountability half of the same problem.

## References
- Paper: https://arxiv.org/abs/2612.05774 (DOI: 10.48550/arXiv.2612.05774)
- Archived workbook + validator: https://doi.org/10.5281/zenodo.24785894 (added by KB enrichment, 2026-12-07)
- Standard crosswalked: ISO/IEC 42001 (Annex A, 38 in-scope controls)
