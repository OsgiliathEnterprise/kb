---
title: 'Security-Aware AI-Assisted Coding: GitHub Actions as a Control Plane'
diataxis: How-to Guide
domain: software-engineering
topic: ai-assisted-dev
source: 'arXiv: Security-Aware AI-Assisted Coding: GitHub Actions as a Control Plane
  (arXiv:2612.35367)'
source_url: https://arxiv.org/abs/2612.35367
date: '2026-12-23'
keywords:
- knowledge-base
- ai-assisted-dev
- software-engineering
- how-to
---
# Prompt, Guide, Verify — Security-Aware Developer–AI Interaction

## Overview

This user study tests whether guidance on secure practices and prompting improves the security of AI-assisted programming. Participants received no AI assistance, unrestricted AI assistance, or security-aware AI assistance with guidance on secure practices and prompting.

## Problem Statement

AI coding assistants can produce insecure code, and developers may not accurately assess that risk. Confidence alone is not a reliable security control: participants in all three conditions reported similar confidence in their code's security.

## Key Findings

- The study involved 53 participants completing five security-sensitive programming tasks under three conditions.
- Insecure submissions accounted for 16.8% of cases with unguided AI assistance, compared with 1.1% with security-aware assistance.
- Highly confident insecure submissions were 5 to 13 times more frequent among participants using AI without guidance.
- Participants in both AI-assisted conditions trusted and relied on assistants to a similar extent, but guided participants more actively supervised them through security-focused prompts, further questioning, and verification of generated solutions.

## How-to: Apply Security-Aware AI Assistance

1. Provide developers with guidance on secure practices and effective prompting before unrestricted AI-assisted coding.
2. Encourage security-focused prompts rather than only asking for a solution.
3. Require further questioning and verification of AI-generated code, especially when the developer is confident.
4. Treat confidence as an unreliable proxy for security; use explicit review and verification.
5. Apply the intervention to existing AI coding assistants; the paper reports that it requires no specialized tooling.

## Relevance to Our Domain

Relevant to AI-assisted development and secure human–AI interaction. The study provides a practical intervention and quantitative outcome measures for reducing insecure AI-generated submissions.

## References

- Paper: https://arxiv.org/abs/2612.35367
- DOI: https://doi.org/10.48550/arXiv.2612.35367
- Conference: accepted at ICSE 2027
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.35367
