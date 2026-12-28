---
title: Scalable Deterministic and Agentic Investigation of FAERS Pharmacovigilance
  Safety Signals in Hematologic Cancers
diataxis: How-to Guide
domain: ai-infrastructure
topic: agent-infrastructure
source: arXiv
source_url: https://arxiv.org/abs/2612.41316
date: 2026-12-24
keywords:
- knowledge-base
- agent-infrastructure
- ai-infrastructure
- how-to
---
# Scalable Deterministic and Agentic Investigation of FAERS Pharmacovigilance Safety Signals in Hematologic Cancers

## Overview

The paper presents a reproducible pipeline for investigating FAERS drug–event signals. Deterministic statistics first identify candidates, structured profiling organizes evidence, and two coordinated LLM agents assess external scientific evidence with deterministic validation and targeted self-correction. A Parquet–DuckDB architecture supports the reported scale of approximately 20.7 million reports.

## Problem Statement

Conventional disproportionality methods produce thousands of drug–event associations that still require investigation. Statistical strength alone does not establish external scientific support, and an agentic review must remain reproducible rather than becoming an untraceable sequence of model judgments.

## Key Contribution

- A three-stage design separating deterministic detection, multidimensional evidence profiling, and agentic external-evidence assessment.
- A Parquet–DuckDB data architecture for large-scale FAERS processing.
- Deterministic validation and targeted self-correction around the LLM stage.
- Separate reporting of investigation completion and external support.

## Procedure

1. Load and process the FAERS reports with the Parquet–DuckDB architecture.
2. In stage 1, compute candidate associations using reporting odds ratio (ROR), proportional reporting ratio (PRR), and empirical Bayes geometric mean (EBGM).
3. In stage 2, profile each candidate along six dimensions: temporal reporting, therapeutic-class consistency, disease context, comedications, patient severity, and FDA labeling.
4. In stage 3, use two coordinated LLM agents to integrate these findings and assess evidence from PubMed and ClinicalTrials.gov.
5. Apply deterministic validation and targeted self-correction, then record completion and external support as separate outcomes.

## Results

- The framework investigated 5,223 candidate signals across myeloma, leukemia, and lymphoma.
- 5,220 signals (99.9%) completed investigation and passed automated validation.
- External evidence supported 41.3–43.5% of core drug–event associations; 42.4–46.2% of signals had at least one supported contextual component.
- External support was negligibly correlated with disproportionality strength, and cross-model assessments were more consistent for core associations than for individual evidence components.

## Relevance to Our Domain

This is a concrete example of agent infrastructure combining deterministic computation with coordinated agents and validation. It is useful as a reference for reproducible evidence pipelines, while the pharmacovigilance results should not be interpreted as clinical guidance.

## References

- Paper: https://arxiv.org/abs/2612.41316
- Code: https://github.com/hosseinsholehrasa/FAERS-Agentic-Investigation
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.41316?fields=title,citationCount,year
