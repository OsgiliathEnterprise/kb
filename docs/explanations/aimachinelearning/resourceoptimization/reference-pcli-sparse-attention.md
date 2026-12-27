---
title: A Progressively Compensated Linear Indexer for Sparse Attention
diataxis: Explanation
domain: ai-machine-learning
topic: resource-optimization
source: arXiv (2612.41318)
source_url: https://arxiv.org/abs/2612.41318
date: '2026-12-24'
keywords:
- knowledge-base
- resource-optimization
- ai-machine-learning
- explanations
---
# A Progressively Compensated Linear Indexer for Sparse Attention

## Overview
PCLI is a sparse-attention indexing method that separates the heads used to identify candidate keys from the heads required for final attention selection. A linear scan uses activation rates from completed query blocks; PCLI† adds nonlinear response restoration on successively smaller pools and prioritizes heads whose residuals varied most across keys in the previous block.

## Technical Specification
- Base PCLI: linear scan guided by activation rates from completed query blocks.
- PCLI†: restores nonlinear responses on progressively smaller pools.
- Head priority: use variation of residuals across keys in the preceding block.
- Frozen-order variant: freeze the first head order; reported mean relative attention output error is 0.036%.
- Evaluation: 24 held-out LongBench v2 contexts with GLM-5.3.

## Reported Results
- Direct reranking baseline: 0.162% mean relative attention output error.
- PCLI†: 0.035% mean relative attention output error at the same estimated scoring budget as direct reranking.
- PCLI† with frozen first head order: 0.036% error.
- The results support using a small subset of index heads for pruning guidance even when final selection still requires all heads.

## Relevance to Our Domain
This is a lookup-style reference for sparse-attention resource optimization. The key distinction is between identifying candidate keys and selecting the final attention set; PCLI exploits that difference to reduce scoring cost while retaining attention-output accuracy in the reported setup.

## References
- Paper: https://arxiv.org/abs/2612.41318
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.41318?fields=title,citationCount,year (citation check unavailable during this run)
