---
title: 'GroupIndex: Accelerating Sparse Attention via Learned Cross-Query Indexing'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: GroupIndex: Accelerating Sparse Attention via Learned Cross-Query
  Indexing (arXiv:2612.37542)'
source_url: https://arxiv.org/abs/2612.37542
date: '2026-12-23'
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# GroupIndex — Cross-Query Indexing for Sparse Attention

## Overview

GroupIndex targets a bottleneck in long-context inference: sparse-attention indexers can scan the full prefix separately for every query. The paper proposes sharing those scans across neighboring queries while preserving the union of keys selected by the group. It trains a surrogate indexer outside the backbone and combines that with hardware-aware grouping to reduce long-context prefill cost.

## Problem Statement

DeepSeek-style sparse attention uses an indexer to choose relevant keys. Scanning the complete prefix for each query is expensive during prefill. Restricting scans to fixed blocks can save work but loses resolution or recall, and averaging queries can dilute the information needed by individual queries. GroupIndex tries to retain per-query selection fidelity while amortizing the indexer work.

## Key Contribution

- A **surrogate indexer** trained offline from cached activations and selection labels, without training the backbone.
- A query-aggregation mechanism that learns head-wise grouping and scoring projections.
- Training toward the **union of native per-query selections**, using the maximum relevance of each key across the group.
- Hardware-aware group width and candidate-budget choices for each layer.
- One prefix scan per group at inference, followed by native-indexer selection.

## Technical Approach

During offline training, cached backbone activations and native selection labels supervise the surrogate. At serving time, queries in a group share a prefix scan; the surrogate scores candidates and the native indexer performs final selection. Group size and candidate budget are adapted to the hardware and layer rather than fixed uniformly.

## Results

On DeepSeek-V4-Flash, the authors report accuracy comparable to full-scan indexing on **LongBench-v2, LongMemEval and RULER** from 64K to 1M tokens. At 1M tokens, GroupIndex provides up to **15.7× faster indexer execution** and **1.92× end-to-end prefill speedup**. These are the paper's reported measurements.

## Relevance to Our Domain

This is relevant to LLM serving and long-context infrastructure. The main design lesson is to reuse expensive indexing work without discarding the union of per-query evidence; that distinction matters when evaluating sparse-attention systems for recall as well as speed.

## References

- Paper: https://arxiv.org/abs/2612.37542
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.37542