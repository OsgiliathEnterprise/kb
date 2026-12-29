---
title: Score AI Vendor Self-Attestation Risk with the OWASP Procurement CLI
diataxis: How-to Guide
domain: security-privacy
topic: ai-agent-security
source: HackerNews
source_url: https://github.com/Aligned-Institute/owasp-llm-procurement-checklist
date: '2026-12-29'
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- how-to
---
# Score AI Vendor Self-Attestation Risk with the OWASP Procurement CLI

The open-source procurement kit maps **30 controls** to OWASP LLM Top 10 v2.0, NIST AI RMF 1.0 / AI 600-1, MITRE ATLAS, and cyber-insurance worksheets. Its central distinction is between a vendor's questionnaire claim and independently verified evidence.

## Procedure

1. Download `rubric/ai_vendor_assessment_rubric.csv` and complete one row per control.
2. Set `status` to exactly one of:
   - `VERIFIED_EMPIRICAL`: supported by independent black-box probing, white-box AST/SAST, or a signed artifact.
   - `SELF_ATTESTED`: a questionnaire or sales-call claim without independent proof.
   - `UNKNOWN`: not answered or not yet evaluated.
   - `FAIL`: a known vulnerability, missing control, or failed test.
3. Preserve `control_id`, `framework`, `category`, `control_name`, `mitre_atlas_id`, `empirically_testable`, `status`, `evidence_url`, and `notes` columns.
4. Run the zero-dependency Python 3 scorer from the repository root:

   ```bash
   python3 scripts/score_vendor_rubric.py rubric/ai_vendor_assessment_rubric.csv --vendor "Acme AI"
   ```

   Add `--json` for machine-readable output suitable for GRC or CI workflows.

## What the score means

- Unverified exposure is `(SELF_ATTESTED + UNKNOWN) / total controls`.
- Rows marked `empirically_testable=true` with `SELF_ATTESTED` or `UNKNOWN` status are listed as testable unverified gaps.
- Any `FAIL` produces a **CRITICAL** verdict requiring remediation and retesting.
- Otherwise, unverified exposure of **50% or more** produces **HIGH UNVERIFIED EXPOSURE**; any smaller nonzero amount produces **MODERATE UNVERIFIED EXPOSURE**.
- A zero unverified percentage produces **EMPIRICALLY VERIFIED** only for the scoped controls and evidence supplied.

The upstream script was exercised with a four-row CSV fixture. It correctly counted one verified control, one self-attested control, one unknown control, and one failure, and returned the CRITICAL verdict because a `FAIL` was present.

## Procurement use

Treat the output as an evidence-triage aid, not a compliance certification or legal opinion. Prioritize testable unverified controls and retain evidence URLs so a later assessor can reproduce the decision.

## References

- [Original repository and procurement kit](https://github.com/Aligned-Institute/owasp-llm-procurement-checklist)
- [Upstream Python scorer](https://raw.githubusercontent.com/Aligned-Institute/owasp-llm-procurement-checklist/main/scripts/score_vendor_rubric.py)
- [OWASP LLM Top 10 vendor assessment](https://aligned-institute.com/tools/owasp-llm-top-10-vendor-assessment)
