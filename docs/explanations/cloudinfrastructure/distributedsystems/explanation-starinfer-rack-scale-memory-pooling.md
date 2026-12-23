---
title: 'StarInfer: Rack-Scale Memory Pooling for Distributed LLM Inference'
diataxis: Explanation
domain: cloud-infrastructure
topic: distributed-systems
source: 'arXiv: StarInfer: Rack-Scale Memory Pooling for Distributed LLM Inference
  (arXiv:2612.35240)'
source_url: https://arxiv.org/abs/2612.35240
date: '2026-12-23'
keywords:
- knowledge-base
- distributed-systems
- cloud-infrastructure
- explanations
---
# StarInfer — Rack-Scale Memory Pooling for Large Scale-Up Inference

## Overview

StarInfer pools and deduplicates inference memory at rack scale in large scale-up domains such as NVIDIA NVL72 and AMD Helios. It addresses duplicated model weights and KV caches across replicas and adds communication management for concurrent transfers between replicas.

## Problem Statement

Large scale-up systems typically host multiple replicas of a model, but existing inference engines let each replica operate independently. This duplicates weights and KV state and does not manage inter-replica communication, including traffic priority and head-of-line blocking. The paper argues that inter-GPU bandwidth has grown faster than memory capacity, making rack-scale pooling increasingly useful.

## Key Contributions

- Cross-replica cache fetching that accounts for prefix reuse when the required state remains available across replicas and host memory.
- Deadline-aware chunking to interleave concurrent transfers and reduce interference based on traffic readiness and deadlines.
- Prefill replicas retain different subsets of model weights and fetch missing layers from other replicas.
- Evaluation on GB200 NVL16 and GB300 NVL72 racks serving multiple replicas of DeepSeek-V3.2, GLM-5.3, Kimi K3, and Qwen3.8.

## Technical Approach

StarInfer combines three mechanisms: reusable cache state is fetched across replicas; concurrent communication is chunked according to readiness and deadlines; and prefill replicas distribute weight subsets instead of duplicating every layer. Together, these designs pool memory while managing interference between transfers.

## Results

- Up to 6.5× the peak throughput of the best host-memory baseline on long-document question answering.
- Up to 3.5× on agentic coding traces.

## Relevance to Our Domain

Relevant to distributed inference, disaggregated memory, and scale-up cluster scheduling. It complements KV-cache reuse systems by addressing duplication across model replicas and communication between them.

## References

- Paper: https://arxiv.org/abs/2612.35240
- DOI: https://doi.org/10.48550/arXiv.2612.35240
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.35240
