---
title: 'Coverage Illusion: Measuring Android TLS Instrumentation Gaps'
diataxis: Explanation
domain: security-privacy
topic: mobile-security
source: arXiv
source_url: https://arxiv.org/abs/2612.31216
date: '2026-12-22'
keywords:
- knowledge-base
- mobile-security
- security-privacy
- explanations
---
# Coverage Illusion: Measuring Android TLS Instrumentation Gaps

**Authors:** Abhinav Saxena and Joel Reardon. **arXiv:** 2612.31216 (cs.CR), submitted 2026-12-18; published at ACM CCS 2026, 15 pages.

## Overview

TLS protects traffic but also hides the data being transmitted from users and researchers. Desktop browsers and iOS centralize TLS handling in a relatively inspectable stack, whereas Android lets apps bundle arbitrary TLS libraries. The paper examines why this makes traffic instrumentation incomplete and builds **Advaita**, an eBPF-based framework intended to expose blind spots in existing approaches.

## Problem Statement

Previous TLS instrumentation techniques have not been compared systematically for effectiveness and completeness. On Android, a technique that works on one app or TLS stack may miss traffic carried by another library or third-party component. The resulting **coverage illusion** is dangerous: an audit can appear clean simply because it did not observe the traffic, while data collection continues elsewhere.

## Key Contribution

- Critically examines **three popular TLS instrumentation approaches** and identifies their limitations.
- Designs and builds **Advaita**, a new eBPF-based TLS instrumentation framework.
- Uses Advaita to uncover blind spots in popular apps known to circumvent analysis, including **TikTok, Instagram, and Snapchat**, as well as apps relying extensively on third-party components.
- Reports that Advaita detects at least **35% more organizations receiving user traffic** and **27% more organizations receiving personally identifiable information** than the next-best approach.
- Documents widespread **potential violations** of Google Play's mandatory developer policies by organizations including ByteDance, Meta, and Google; **35** of these were detected exclusively by the authors' approach and appear to violate platform rules for app removal.

## Technical Approach and Publication Details

Advaita uses eBPF instrumentation to observe TLS traffic across Android's more fragmented library landscape. The paper is published in the *Proceedings of the 2026 ACM SIGSAC Conference on Computer and Communications Security (CCS '26)*, pp. 3744–3758, with DOI **10.1145/3830454.3846690**. The arXiv record also points to an artifact repository at `https://github.com/xandfury/advaita_artifacts`.

## Relevance to Our Domain

This note strengthens the KB's mobile-security and privacy-audit coverage. Its main lesson is to treat **missing observations as missing coverage**, not as evidence of missing data collection. For Android privacy testing, the choice of instrumentation stack and the handling of bundled TLS libraries can materially change the conclusions about third-party receivers and PII flows.

## References

- Paper: https://arxiv.org/abs/2612.31216
- PDF: https://arxiv.org/pdf/2612.31216
- ACM DOI: https://doi.org/10.1145/3830454.3846690
- Artifact: https://github.com/xandfury/advaita_artifacts
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.31216
