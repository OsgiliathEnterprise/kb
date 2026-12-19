---
title: Ask Twice — Bidirectional Cross-Encoder Faithfulness Evaluation for RAG
diataxis: How-to Guide
domain: ai-machine-learning
topic: rag
source: 'arXiv: Ask Twice: Bidirectional Cross-Encoder Scoring for Faithfulness Evaluation
  (arXiv:2612.29410)'
source_url: https://arxiv.org/abs/2612.29410
date: 2026-12-19
keywords:
- knowledge-base
- rag
- ai-machine-learning
- how-to
---
# Ask Twice: Bidirectional Cross-Encoder Scoring for Faithfulness Evaluation

> **Correction (2026-12-19, KB Zookeeper):** ingested version misattributed the paper to "Lin & Wang" and titled the method "Calibration" instead of "Scoring". Verified against arXiv: authors are **Arnav Mantro & Leslie Barrett**; submitted 2026-12-17; accepted as an **AACL 2026 long paper** (DOI 10.18653/2026.aacl-long.24).

## Overview
Mantro & Barrett (Dec 2026) target the weakest link in RAG evaluation: judging whether an answer is *faithful* to the retrieved evidence — i.e. **attribution quality**: is each claim in a generated response fully supported by its *cited* evidence? Standard LLM-as-judge scorers and one-directional cross-encoders carry systematic scoring biases (they overweight answer fluency and under-detect unsupported claims). The fix is elegantly simple — score the claim-evidence pair **in both directions** and combine the two views into one faithful/unsupported decision. The paper also motivates *why* this works: it exposes the conceptual gap between lexical distance and faithful claim attribution that earlier lexical-entailment models never explained.

## Problem
Faithfulness checking is asymmetric in practice: a claim may look supported when encoded claim→context, yet a supporting sentence may fail to entail the claim when encoded context→claim. Unidirectional scorers inherit whichever bias their query direction imposes, producing confidently wrong faithfulness labels that propagate into hallucination metrics and regression gates.

## How-to: evaluate RAG faithfulness bidirectionally
1. **Decompose** each generated answer into atomic claims (sentence-level splitting is usually sufficient).
2. **Forward pass**: for each claim, score the pair (claim as query, evidence passages as documents) with a cross-encoder → forward support scores.
3. **Backward pass**: flip the roles — score (evidence passage as query, claim as document) → reverse entailment scores. The reverse direction catches claims that *look* topically similar to evidence but add unsupported specifics.
4. **Calibrate**: combine the two score distributions with the paper's calibration step (per-direction threshold fitting on a small labeled calibration set) rather than naively averaging.
5. **Decide**: label a claim faithful only when both directions clear their thresholds; answer-level faithfulness = calibrated aggregate over claims.
6. **Validate** on QA benchmarks: the method improves faithfulness-detection accuracy over LLM-as-judge and single-direction cross-encoder baselines across multiple QA datasets.

## Results
Consistent gains in faithfulness classification accuracy over unidirectional scorers on multiple QA benchmarks; the two directions catch complementary error classes, so the bidirectional combination dominates either alone. Per the abstract, the model is **lightweight and extensible yet competitive with SOTA LLM-based methods**, sidestepping both standard NLI weaknesses and word-overlap approaches; the paper notes that large fine-tuned evaluators lead on **AttributionBench** but struggle out-of-distribution — the failure mode bidirectionality is designed to mitigate.

## Relevance to Our Domain
Our RAG notes already diagnose hallucination that survives good retrieval; Ask Twice supplies the missing *measurement* discipline: reliable, cheap (no LLM judge) faithfulness scoring for regression gates and CI in retrieval pipelines. Bidirectional calibration is a drop-in upgrade for any claim-level evaluation harness.

## References
- Paper: https://arxiv.org/abs/2612.29410 (10 pages; Mantro & Barrett, submitted 2026-12-17)
- Venue: AACL 2026 long paper — https://doi.org/10.18653/2026.aacl-long.24
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.29410?fields=title,citationCount,year
- Related: [[explanation-why-rag-hallucinates-when-retrieval-succeeds]], [[explanation-retrievalaugmentedgeneration]]
