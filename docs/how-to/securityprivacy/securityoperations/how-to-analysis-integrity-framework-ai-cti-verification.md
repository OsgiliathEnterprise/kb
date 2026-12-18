---
title: 'Catch the Ghost: The Analysis Integrity Framework for Multi-Layer Verification
  of AI-Generated Threat Intelligence'
diataxis: How-to Guide
domain: security-privacy
topic: security-operations
source: 'arXiv: Catch the Ghost: The Analysis Integrity Framework for Multi-Layer
  Verification of AI-Generated Threat Intelligence (arXiv:2612.25989)'
source_url: https://arxiv.org/abs/2612.25989
date: 2026-12-18
keywords:
- knowledge-base
- security-operations
- security-privacy
- how-to
---
# Catch the Ghost: The Analysis Integrity Framework for Multi-Layer Verification of AI-Generated CTI

## Objective

Put a systematic QA gate in front of **AI-generated Cyber Threat Intelligence (CTI) reports** before analysts act on them. AI-written CTI suffers four recurring failure families: fabricated vulnerability identifiers (invented CVEs), wrong threat-actor attribution, hallucinated IOCs, and erroneous MITRE-style technique mapping. The Analysis Integrity Framework (AIF) is a 12-layer post-execution verification pipeline that detects and classifies these errors, plus a deployable 4-layer production subset ("AIF Core") already validated on 304 real analyses across 14 analysis types.

## Procedure

1. **Generate the CTI report** with your LLM pipeline (LLM output is treated as untrusted input).
2. **Run field-level fact verification.** Every atomic claim gets checked against authoritative sources: CVE IDs resolved against the CVE store, IOCs validated for existence/format/history, actor attributions cross-checked.
3. **Grade source reliability.** Each supporting source receives a reliability grade; claims resting solely on low-grade sources are flagged rather than passed through.
4. **Cross-source contradiction detection.** Compare claims against independent sources; contradictions are surfaced with provenance rather than silently resolved.
5. **Self-consistency checking.** Re-derive key conclusions and test internal coherence of the report (dates, attribution chains, technique-to-actor consistency).
6. **Source lineage enforcement.** Require every claim to carry a traceable lineage to an ingested source; claims with orphan lineage are rejected or quarantined.
7. **Classify findings against the CTI error taxonomy** (15 error classes) so SOC teams can route error types to the right remediation (prompt fix, retrieval fix, human review).
8. **Choose your deployment tier:**
   - *Full AIF (12 layers)* — research-grade recall for high-stakes reporting.
   - *AIF Core (4 layers)* — lightweight production variant, running in production on 304 analyses; use when latency/cost budget is tight.
9. **Regression-test with the benchmark corpus.** The authors release 28 synthetic CTI reports with **77 injected errors across 15 error classes** — use it as a CI suite when changing models or prompts.

## Evidence

| Metric | Full AIF |
|---|---|
| Recall | **94.8%** |
| Precision | **62.4%** |
| F1 | **0.753** |
| Error classes at 100% recall | **13 / 15** |

Evaluated additionally on four real-world OSINT investigations. The precision figure is the honest trade-off: the framework is tuned to catch ghost errors, so analyst triage of flagged claims remains necessary.

## Operational Notes

- The 15-class CTI error taxonomy is reusable on its own as an annotation scheme for red-teaming your own AI-CTI pipeline.
- Post-execution placement matters: AIF runs *after* the analysis pipeline, making it model-agnostic and integrable as a SOC pipeline stage (similar in spirit to LLM-output validation gates in CI).
- Gap left open: 2 of 15 error classes fall below 100% recall — treat those classes as mandatory human-review lanes.

## Relevance to Our Domain

Extends our AI-verification line (MAGVER multi-agent verification, formal spec conformance for agentic coding) into security operations: SOC adoption of generative AI needs exactly this integrity layer, and the open-source implementation + reproducible corpus make it adoptable incrementally via AIF Core.

## References

- Paper: https://arxiv.org/abs/2612.25989
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.25989
