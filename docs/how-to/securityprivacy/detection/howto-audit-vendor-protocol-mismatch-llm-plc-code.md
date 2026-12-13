---
title: 'Real Package, Wrong Controller: Static Auditing of Vendor--Protocol Mismatches
  in LLM-Generated PLC Code'
diataxis: How-to Guide
domain: security-privacy
topic: detection
source: 'arXiv: Real Package, Wrong Controller: Static Auditing of Vendor--Protocol
  Mismatches (arXiv:2611.33227)'
source_url: https://arxiv.org/abs/2611.33227
date: 2026-11-28
keywords:
- knowledge-base
- detection
- security-privacy
- how-to
---
# Auditing Vendor–Protocol Mismatches in LLM-Generated PLC Code

## Overview
LLMs now generate Python that drives industrial protocols on programmable logic controllers, but existing code-grounding checks only ask whether an imported package *exists* — not whether it is appropriate for the declared industrial target. This paper defines the **metadata-conditioned, import-level vendor–protocol incompatibility** problem and builds *Proteus-OT*, a label-free static verifier over a version-pinned graph of documented bindings. The how-to below operationalises its method for anyone auditing AI-generated OT code.

## Problem Statement
A generated script that targets a Siemens S7 controller but imports a library that only speaks Modbus-to-Rockwell bindings may import and run flawlessly — every symbol exists — yet be fundamentally wrong for the declared target. Existence-based hallucination checks are blind to this class, and in OT the consequence is a silent control-path defect.

## Procedure (as proposed by the paper)
1. **Pin the target metadata.** Every generated script must carry declared target metadata (vendor, protocol, model). Without it, the audit condition is undefined — the check is *metadata-conditioned*.
2. **Build a version-pinned binding graph.** Assemble a graph of documented vendor↔protocol↔library bindings (which library versions legitimately speak which protocols to which vendors' controllers), pinned by version so results are reproducible.
3. **Extract imports and call graph.** For each script, resolve imports to graph nodes; check whether the imported package's documented bindings are compatible with the declared target.
4. **Grade the finding.** The paper evaluates three progressively stricter levels:
   - import-level mismatch: **20.4%** of 883 generated scripts (180 scripts);
   - restricted to single-vendor targets: **16.3%**;
   - requiring the offending library to actually reach a protocol-communication call: **14.2%** (read as corpus-metadata-conditional, not verified intent).
5. **Emit an inspectable witness.** Every positive must ship with evidence (import path → call chain → binding-graph edge) so a human can adjudicate; none of the 28 adjudicable human-written control files carried a mismatch (sample too small for prevalence).
6. **Do not trust provenance classifiers.** The paper's side audit found character n-grams reach macro-F1 1.000 separating machine- from human-written files under task/model/vendor-disjoint splits — driven substantially by a trailing newline present in 95.2% of human files and 0% of generated ones. On repository-labelled corpora this is style classification, **not authorship detection**.

## Results
- 96.6% of mismatching scripts in the balanced subset import packages and call methods that *exist* — an existence baseline flags none of them, proving the check targets a genuinely missed class.
- Mismatch prevalence 14.2–20.4% depending on strictness level.

## Relevance to Our Domain
Directly actionable for DevSecOps pipelines that accept LLM-generated code touching OT/ICS: add a vendor–protocol consistency gate alongside dependency existence checks. The witness-required design fits CI review workflows, and the provenance-classifier caution is a warning against "AI-code detectors" trained on repository-labelled data.

## References
- Paper: https://arxiv.org/abs/2611.33227
- Related in vault: [[howto-self-evolving-static-analysis-llm-pseudo-labeling]] (security-privacy/detection)
