---
title: 'CyberHawk-NewsOSINT: Bilingual Cybersecurity News Corpus with LLM-Extracted
  Entities'
diataxis: Explanation
domain: security-privacy
topic: security-operations
source: 'arXiv: Bless Me, for I Have OSINT: A Multi-Source Data Set of Bilingual Cybersecurity
  News Articles (arXiv:2612.28960)'
source_url: https://arxiv.org/abs/2612.28960
date: 2026-12-20
keywords:
- knowledge-base
- security-operations
- security-privacy
- explanations
---
# CyberHawk-NewsOSINT: Bilingual Cybersecurity News Dataset

## Overview
CyberHawk-NewsOSINT is a curated, pre-processed dataset of **214 cybersecurity news articles** published by five Czech and Slovak sources between **October 2023 and October 2025**, released as an open, extendable, versioned resource with per-article provenance metadata. Every article carries LLM-extracted structured information, making it directly usable for threat-intelligence research, feed monitoring, and news-corpus analysis.

## Problem Statement
No open, pre-processed dataset previously combined multiple Czech/Slovak cybersecurity news sources with machine-extracted structured metadata. Existing corpora are English-centric and require bespoke scraping and cleaning pipelines, hindering reproducible research on regional cyber threat landscapes (Czech Republic, Slovakia, broader Visegrad region).

## Dataset Specification

| Property | Value |
|---|---|
| Articles | 214 |
| Languages | Czech and Slovak |
| Sources | 5 cybersecurity news sites |
| Time span | Oct 2023 – Oct 2025 |
| Extraction model | Claude Opus 5 |
| Provenance | per-article source URL + timestamp |
| License | CC BY-NC 4.0 |

### Per-article fields
- Title
- Threat **categories**
- Threat **scope** classification
- **CVE IDs**
- **MITRE ATT&CK techniques**
- **Threat-actor names**
- **Malware names**

## Extraction Pipeline
The pipeline combines **heuristic parsing** (for structural fields: title, date, URL) with an **LLM-driven named-entity extraction phase** using Claude Opus 5 for semantic fields (CVEs, ATT&CK techniques, actors, malware, categories). The design explicitly addresses three challenges: limited corpus availability, low-resource languages, and reliable entity normalization.

## Evaluation
- **75 %** of extracted entities verified against external databases.
- Human evaluation confirms extraction **consistency, completeness, and reliability**.
- Demonstrates LLM-based extraction is viable for low-resource-language threat intelligence, while flagging entity normalization as the remaining hard problem.

## Intended Uses
1. Research on the cybersecurity threat landscape (specifically Czech/Slovak/Visegrad regions).
2. Cybersecurity feed-analysis and monitoring tools.
3. News-corpus analysis (topic modeling, trend detection).
4. Benchmarking NER/entity-normalization systems for threat-intelligence fields.

## Relevance to Our Domain
- **Security Operations / Threat Intel**: directly parallels this KB's feed-monitoring and threat-detection coverage; a template for turning news feeds into structured TI.
- **LLM-assisted extraction**: concrete evidence for using frontier LLMs for TI entity extraction with external-DB verification loops (75 % verification rate is the honest baseline).
- **Data provenance**: the per-article URL+timestamp provenance pattern matches the KB's citation discipline for automated enrichment pipelines.

## References
- Paper: https://arxiv.org/abs/2612.28960
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.28960 (403 rate-limited at run time; arXiv API metadata verified)
