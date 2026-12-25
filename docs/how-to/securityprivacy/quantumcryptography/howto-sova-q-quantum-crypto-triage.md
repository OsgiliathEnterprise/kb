---
title: SOVA-Q — Source-Verified Triage for Quantum-Vulnerable Cryptography
diataxis: How-to Guide
domain: security-privacy
topic: quantum-cryptography
source: 'arXiv: Don''t Trust, Certify: Neuro-Symbolic Triage of Quantum-Vulnerable
  Cryptography (arXiv:2612.40263)'
source_url: https://arxiv.org/abs/2612.40263
date: '2026-12-25'
keywords:
- knowledge-base
- quantum-cryptography
- security-privacy
- how-to
---
# SOVA-Q — Source-Verified Triage for Quantum-Vulnerable Cryptography

**Author:** Lei Zhang  
**Subjects:** cs.CR, cs.SE

## Overview

SOVA-Q is a neuro-symbolic triage method for deciding which source occurrences of quantum-vulnerable cryptography should be changed during post-quantum migration and which can be dismissed. Its central design separates semantic interpretation from dismissal authority: heuristics and LLM roles propose interpretations, while source-based verification authorizes removal.

## Problem Statement

Fault-tolerant quantum computers running Shor's algorithm threaten widely deployed RSA and elliptic-curve cryptography. Migrating affected software requires an inventory of occurrences and a reliable way to distinguish code that must be modified from code that is safe to dismiss. A single LLM baseline can miss important positives.

## Key Contribution

- Separates semantic review from the authority to dismiss an occurrence.
- Uses heuristics and LLM roles to propose interpretations, but requires source-based verification before removal.
- Adds a symbolic dismissal layer without additional LLM requests over the multi-agent baseline.
- Includes a separate C++ feasibility pilot.

## Technical Approach

1. Inventory candidate cryptographic occurrences in the source tree.
2. Use heuristics and LLM roles to propose possible interpretations of each occurrence.
3. Check source obligations and context before allowing an occurrence to be dismissed.
4. Keep occurrences for migration review when source-based verification does not authorize dismissal.
5. Record the remaining changes for human review and migration planning.

## Results

- Evaluated on **602 historical occurrences** in Python, Java, and JavaScript.
- Retained **297 of 298** reference positives.
- Compared with a single-LLM baseline, recall increased from **88.59% to 99.66%** and F1 from **66.17% to 70.55%**.
- Across four LLMs, replaying identical role judgments with source-obligation dismissal improved F1 by **3.96–4.66 percentage points**.
- The C++ pilot comprised **36 component questions and 16 configuration questions**.
- The symbolic layer required no additional LLM requests over the multi-agent baseline.

## Relevance to Our Domain

This is a practical approach to cryptographic inventory and migration triage. The important security property is that an LLM's interpretation is not sufficient authority to delete or dismiss a vulnerable occurrence; source-based verification provides the check.

## References

- Paper: https://arxiv.org/abs/2612.40263
- PDF: https://arxiv.org/pdf/2612.40263
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.40263
