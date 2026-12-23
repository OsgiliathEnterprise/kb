---
title: 'RAG over LLM-Wikis: Per-Stage Failure Attribution'
diataxis: How-to Guide
domain: ai-machine-learning
topic: rag
source: 'arXiv: RAG over LLM-Wikis: Per-Stage Failure Attribution (arXiv:2612.35420)'
source_url: https://arxiv.org/abs/2612.35420
date: '2026-12-23'
keywords:
- knowledge-base
- rag
- ai-machine-learning
- how-to
---
# RAG over Compiled LLM-Wikis vs. Raw Documents

**Authors:** Callin M. Switzer and Juan Pablo De la Cruz Weinstein

## Overview

An LLM-wiki is a collection of cross-referenced topic pages compiled by an LLM from source documents. This paper asks whether retrieving from such a wiki improves answer quality or reduces query cost. Its main methodological contribution is to attribute each missing reference fact to the first stage that failed: sources, compilation, retrieval, or answer generation.

## Problem Statement

A compiled wiki can look cleaner and more convenient than raw documents, but a quality improvement is not guaranteed. Compilation itself can omit facts, retrieval can miss pages, and generation can fail to use retrieved evidence. Treating the final answer as a single black box hides which stage needs repair. Cost analysis must also separate per-query retrieval cost from the one-time wiki compilation cost.

## Procedure

1. Define answer quality as **claim recall**: the fraction of reference facts present in an answer.
2. Build a cross-referenced wiki from the raw corpus using an LLM.
3. Ask the same single-hop questions against both the wiki and its raw sources, using a file-browsing agent.
4. For every missing reference fact, assign it to the **first** failing stage in the order: sources → compilation → retrieval → answer generation.
5. Compare claim recall and per-query token use between the two retrieval bases.
6. Measure the one-time compilation cost separately, especially as corpus size and input token budgets grow.
7. Repeat the comparison at several corpus sizes and on multi-hop questions before concluding that a wiki helps.

The attribution method can extend to ordered pipelines where one agent treats another agent's output as ground truth, provided the stage order is explicit.

## Results

- Wikis were built from 150 to 600 EnterpriseRAG-Bench documents with Claude Sonnet 4.6 and Qwen3-32B; 100 single-hop questions were answered from each wiki and its raw sources.
- Claim recall showed no systematic wiki advantage. Only two of eight comparisons were significant, and they pointed in opposite directions: Claude had higher recall on raw sources at 600 documents, while Qwen had higher recall on the wiki at 150 documents.
- Qwen's compilation loss grew when inputs exceeded the 16K-token input budget.
- On multi-hop questions, recall did not differ significantly between wiki and raw sources.
- Wiki retrieval used about half the query tokens of raw retrieval, but one-time compilation cost grew superlinearly with corpus size.

## Relevance to Our Domain

This is a practical evaluation procedure for RAG systems. The result warns against assuming that an LLM-compiled index improves quality: cheaper retrieval and better answers are separate objectives. The first-failure attribution method is also reusable for diagnosing multi-agent pipelines.

## References

- Paper: https://arxiv.org/abs/2612.35420
- HTML: https://arxiv.org/html/2612.35420v1
- PDF: https://arxiv.org/pdf/2612.35420
- DOI: https://doi.org/10.48550/arXiv.2612.35420
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.35420
