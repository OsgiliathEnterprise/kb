---
title: 'VeriMig: A Verification-Gated LLM Framework for Sybase ASE to SQL Server Migration'
diataxis: How-to Guide
domain: software-development
topic: ai-assisted-development
source: 'arXiv: VeriMig: A Verification-Gated LLM Framework for Sybase ASE to SQL
  Server Migration (arXiv:2612.04670)'
source_url: https://arxiv.org/abs/2612.04670
date: 2026-12-02
keywords:
- knowledge-base
- ai-assisted-development
- software-development
- how-to
---
# VeriMig: How to Gate LLM Code Migration Behind Verification Stages (Sybase ASE → SQL Server)

## Overview
VeriMig is a recipe for using LLMs to translate SAP ASE (Sybase) Transact-SQL to Microsoft SQL Server where "compiles" ≠ "behaves". The core pattern: put each translation behind **four verification gates**, and feed only the first two back into the model's repair loop so that reference translations never shape the code they score.

## When to Use This Pattern
Any LLM-driven legacy-code migration (dialects, APIs, frameworks) where: (a) a compiled result can still be semantically wrong, (b) you have or can build reference translations, (c) differential execution is possible.

## Procedure
1. **Build a dialect-difference taxonomy first.** VeriMig contributes 15 categories of ASE→SQL Server differences; encode them as a checklist prompt. This alone lifted the strongest local model's agreement with references from **53.0% → 81.1%** (helped all five local models).
2. **Generate translations with the checklist**, then run four gates:
   - Gate 1 — *Deployment*: does it compile/deploy on the target?
   - Gate 2 — *Dialect lint*: any residual ASE constructs left?
   - Gate 3 — *Differential execution* against a reviewed reference translation.
   - Gate 4 — *Data reconciliation* of outputs.
3. **Close the repair loop only with gates 1–2.** Feedback from the reference-based gates 3–4 is withheld from the model, preventing references from leaking into the translations they score.
4. **Reconcile data with per-row hashes over an unambiguous row encoding.** VeriMig's fault-injection study: only this scheme detected every tested data fault.
5. **Evaluate honestly against references** — but remember 14 of the 46 corpus cases rely on *documented*, not executed, ASE semantics (no ASE server available).

## Results (what to expect)
- Strongest local model: 53.0% (plain prompt) → 81.1% (checklist) → 87.9% (+repair loop; the repair gain was **not significant**).
- Held-out procedures: 33.3% (plain) → 66.7% (repair).
- **40.2%** of plain-prompt translations compiled and passed the lint yet disagreed with the reference — the exact blind spot gate-heavy pipelines must catch.
- Hosted reference model: 97.0% plain, 100.0% with checklist → the failures are a property of smaller local models, not of the task framing.

## Artifacts
46 development cases + 6 held-out procedures, the 15-category taxonomy, evaluations of 5 locally hosted code models; all released.

## Relevance
A transferable verification-gating blueprint for our AI-assisted migration work: checklist-before-prompt is the cheap win; reference-isolated repair loops and row-hash reconciliation are the structural guarantees.

## References
- Paper: https://arxiv.org/abs/2612.04670
