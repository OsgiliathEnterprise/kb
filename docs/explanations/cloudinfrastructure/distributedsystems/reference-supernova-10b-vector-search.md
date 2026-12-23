---
title: 'Supernova: Scaling Vector Search Evaluation to 10 Billion Vectors'
diataxis: Explanation
domain: cloud-infrastructure
topic: distributed-systems
source: 'arXiv: Supernova: Scaling Vector Search Evaluation to 10 Billion Vectors
  (arXiv:2612.37646)'
source_url: https://arxiv.org/abs/2612.37646
date: 2026-12-23
keywords:
- knowledge-base
- distributed-systems
- cloud-infrastructure
- explanations
---
# Supernova — 10 Billion-Vector Search Evaluation

## Overview

Supernova is an open-source toolkit for distributed embedding generation and scalable nearest-neighbor search. It also releases large vector-search benchmarks, including Qdrant-FineWeb-10B, with dense and sparse vectors, text, metadata, and exact ground truth for recall evaluation.

## Problem Statement

Vector-database benchmarks have not kept pace with modern retrieval workloads. Many lack filtered, sparse, or multi-vector retrieval; payloads and metadata; and ground-truth results for recall evaluation. Building representative benchmarks requires embedding generation across diverse models and frameworks, plus nearest-neighbor search over billions of vectors that exceed single-node storage.

## Key Contribution

- Provides distributed embedding generation and scalable NN-search in one open-source toolkit.
- Releases three benchmarks, including Qdrant-FineWeb-10B.
- Supports dense, sparse, multi-vector, and filtered search evaluation.
- Computes exact ground truth at a scale that makes recall evaluation practical.

## Technical Approach and Reference Facts

- **Benchmark:** Qdrant-FineWeb-10B (Q-FineWeb-10B).
- **Scale:** 50+ TiB, with 10 billion dense vectors and 10 billion sparse vectors, alongside FineWeb text and metadata.
- **Ground-truth computation:** 120,000 dense, sparse, and filtered queries over Q-FineWeb-10B.
- **Infrastructure:** 20 EC2 instances.
- **Ground-truth time:** 41.6 minutes.
- **Reported cost:** $32.41.

The toolkit's distributed embedding and NN-search components are the mechanisms used to construct these benchmarks and to evaluate exact search across retrieval workloads.

## Results

- Across dense, sparse, multi-vector, and filtered search, Supernova matches or exceeds existing baselines.
- Dense search outperforms FAISS by up to **2.17×** and cuVS by up to **3.65×**.
- Exact ground truth for the 120,000-query workload is computed in **41.6 minutes** on **20 EC2 instances** for **$32.41**.

## Relevance to Our Domain

This is a reference for distributed retrieval benchmarks and large-scale exact-search evaluation. It is useful when comparing vector-database systems at a scale where single-node benchmarks are no longer representative.

## References

- Paper: https://arxiv.org/abs/2612.37646
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.37646
