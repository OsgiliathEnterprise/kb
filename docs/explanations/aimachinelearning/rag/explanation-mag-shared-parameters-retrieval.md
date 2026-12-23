---
title: 'MAG: Unifying Retrieval, Reranking, and Search Planning through Shared Parameters'
diataxis: Explanation
domain: ai-machine-learning
topic: rag
source: 'arXiv: MAG: Unifying Retrieval, Reranking, and Search Planning through Shared
  Parameters (arXiv:2612.37124)'
source_url: https://arxiv.org/abs/2612.37124
date: 2026-12-23
keywords:
- knowledge-base
- rag
- ai-machine-learning
- explanations
---
# MAG — Shared Parameters for Agentic Retrieval

## Overview

MAG investigates whether retrieval, reranking, and search planning can share one set of weights while specializing through their inputs and computational depth. Its central observation is that a multi-hop query often contains an entity linking the current passage to the original question, so giving a reranker both the question and the query can be more useful than simply making the reranker deeper.

## Problem Statement

Agentic RAG systems frequently assign retrieval, reranking, and planning to separate models. That modularity can improve specialization, but it also increases model management, memory use, and inference complexity. MAG asks how much can be unified in one 4B model without losing task performance.

## Key Contribution

- Uses input information and layer depth to specialize stages within a shared parameter set.
- Shows that question-plus-query context can outperform a larger reranker given only the question.
- Uses a shallow filter to avoid running full-depth rescoring on every passage.
- Demonstrates MAG with retrieval, filtering, rescoring, and planning in one 4B model.

## Technical Approach

MAG allocates different computational depths to different stages of one model: the first four layers for retrieval, twelve for filtering, and all 32 for rescoring and planning. A shallow filter selects a small subset of passages for full-depth rescoring. The reranking experiments isolate the value of the query entity by comparing question-only and question-plus-query inputs and by masking the entity.

## Results

- On identical later-hop MuSiQue candidate sets, a 12-layer reranker with question and query reaches **54.0% recall@10**, versus **50.0%** for a 32-layer reranker with the question alone.
- Masking the linking entity reduces the 12-layer score to **43.5%**.
- Rescoring only **20 of 100 passages** at full depth cuts reranking time by **26%** at similar final recall.
- MAG reaches **94.85% final recall@10** on MuSiQue.
- Separate task adapters add **0.7 percentage points** of test recall but increase merged-inference peak GPU memory from **13.7 GB to 20.9 GB**.

## Relevance to Our Domain

This is relevant to RAG architecture and efficient multi-hop retrieval. It provides concrete evidence that shared parameters can be practical when each stage is specialized by input and depth, rather than by separate models.

## References

- Paper: https://arxiv.org/abs/2612.37124
- Model: https://huggingface.co/DeepLethe/MAG-4B
- Code: https://github.com/deeplethe/mag
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.37124
