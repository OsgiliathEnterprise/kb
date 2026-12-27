---
title: Post-hoc Dimensionality Reduction of Text Embeddings — Benchmark Reference
diataxis: Explanation
domain: data-engineering
topic: embeddings
source: arXiv (2612.29450)
source_url: https://arxiv.org/abs/2612.29450
date: 2026-12-27
keywords:
- knowledge-base
- embeddings
- data-engineering
- explanations
---
# On Post-Hoc Dimensionality Reduction of Text Embeddings

## Overview

The paper studies post-hoc dimensionality reduction for modern text embeddings across multiple backbones, compression ratios and downstream tasks. It evaluates four embedding models — Jina, MPNet, multilingual GTE and Qwen3-Embedding-0.6B — with target dimensions including 512, 256, 128, 64, 32 and 2 (512 is tested for Qwen only). The evaluation covers semantic textual similarity, retrieval, classification and clustering from MTEB.

## Methods Compared

The baselines include random dimension selection, random projection, a single-layer autoencoder and PCA. Truncation and Matryoshka Representation Learning are included as reference points; the paper notes that MRL is trained into the embedding model rather than being a purely post-hoc method. The authors also propose **GeoPres**, a linear map trained to preserve pairwise distances in the reduced space.

## Results

GeoPres is the strongest method on average in the paper's comparisons and statistically significantly outperforms the other methods, including more costly non-post-hoc approaches. PCA remains a competitive baseline, while random projection, random selection and the autoencoder underperform on average; the autoencoder also shows training instability. The paper finds that preserving similarity rankings correlates strongly with downstream task utility.

## Practical Use

Choose a reduction method according to the downstream task and the desired retention ratio rather than assuming one universal winner. The paper provides empirical profiles across tasks and retention ratios rather than one universal compression factor.

## Paper details

- **Authors:** Konstantinos Kalyfommatos, Andrianos Michail, Marius Huber, Bill Psomas, Simon Clematide, and Juri Opitz.
- **Submission and venue metadata:** submitted 17 December 2026; listed for EACL 2027 Findings; subjects cs.CL and cs.IR.
- **Post-hoc meaning:** the embedding model remains frozen; the reduced representation is learned afterward without retraining the original model.

## References

- Paper: https://arxiv.org/abs/2612.29450 — *On Post-Hoc Dimensionality Reduction of Text Embeddings*.
- Full text checked on 2026-12-25: https://arxiv.org/html/2612.29450
- Code: https://github.com/konstantinoskalyfommatos/geopres
- Reduced embedding models: https://huggingface.co/collections/kkalyfo/geopres-projections
