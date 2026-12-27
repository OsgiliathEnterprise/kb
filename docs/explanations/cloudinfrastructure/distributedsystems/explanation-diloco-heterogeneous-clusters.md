---
title: Scalable Decentralized Training on Heterogeneous GPU Clusters
diataxis: Explanation
domain: cloud-infrastructure
topic: distributed-systems
source: arXiv
source_url: https://arxiv.org/abs/2612.39911
date: 2026-12-23
keywords:
- knowledge-base
- distributed-systems
- cloud-infrastructure
- explanations
---
# Scalable Decentralized Training on Heterogeneous GPU Clusters

## Overview
The paper extends Distributed Low-Communication training, or DiLoCo, to clusters with different GPU counts and hardware vendors. It explains how unequal compute throughput can destabilize decentralized optimization and evaluates gradient weighting, learning-rate scaling, and momentum look-ahead as countermeasures.

## Problem Statement
DiLoCo reduces communication by letting workers perform many local optimization steps before synchronization, making geographically distributed or bandwidth-constrained clusters attractive. Existing implementations often assume equal-sized clusters. Unequal throughput causes different local divergence, so simply connecting heterogeneous workers is not sufficient for stable convergence.

## Key Contribution
- Ports the open-source Prime framework to AMD GPUs and demonstrates cross-vendor training between AMD Instinct MI250 and NVIDIA V100 clusters.
- Replaces a shard-aligned device mesh with a leader-based scheme that supports clusters of unequal size.
- Studies throughput-based pseudo-gradient weighting, learning-rate scaling, and a momentum look-ahead outer update.
- Reports negative results for asynchronous DiLoCo and for a FedProx proximal term in this setting.

## Technical Approach
Each cluster performs local inner optimization and sends pseudo-gradients through a cluster leader. Leaders exchange updates before an outer optimizer step redistributes the model to all ranks. To account for unequal data and compute, pseudo-gradients can be weighted by each cluster's share of the global batch and inner learning rates can be scaled with cluster batch size; a momentum look-ahead outer update is another tested option.

## Results
- Llama 2 models of 40M and 150M parameters trained stably across 8:1, 8:2, and 8:4 cluster configurations with the tested techniques.
- In the 8:1 setting, every tested variant reached lower perplexity than an equal-sized synchronous DiLoCo baseline at the same global batch size.
- Cross-vendor training across AMD MI250 and NVIDIA V100 clusters closely matched a homogeneous run.
- An asynchronous DiLoCo variant plateaued well above its synchronous counterpart, and FedProx did not reduce local divergence enough to help convergence.

## Relevance to Our Domain
This note belongs to distributed systems because it concerns low-communication coordination across heterogeneous infrastructure. It is useful for reasoning about DiLoCo deployment, but the small-model experiments should not be read as a guarantee for frontier-scale training.

## References
- Paper: https://arxiv.org/abs/2612.39911
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.39911?fields=title,citationCount,year (citationCount 0 at check)
- Related OpenDiLoCo framework announcement: https://www.primeintellect.ai/blog/opendiloco
