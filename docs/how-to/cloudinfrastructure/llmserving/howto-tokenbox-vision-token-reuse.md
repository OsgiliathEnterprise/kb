---
title: 'TokenBox: Reusing Vision Tokens for Fast and Efficient VLM Serving'
diataxis: How-to Guide
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: TokenBox: Reusing Vision Tokens for Fast and Efficient VLM Serving
  (arXiv:2612.40534)'
source_url: https://arxiv.org/abs/2612.40534
date: '2026-12-25'
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- how-to
---
# TokenBox: Reusing Vision Tokens for Fast and Efficient VLM Serving

## Overview

TokenBox is a cache-management system for serving vision-language models with vLLM. It stores vision tokens alongside KV caches and manages the two together, dividing storage capacity as the workload shifts. For each request, it decides which KV caches to fetch and which to recompute from vision tokens. Existing serving systems instead rely on a KV cache, an embedding cache, or both.

## Problem Statement

Video understanding and video agents repeatedly read the same frames. KV and embedding caches can be too large to retain for many concurrent users, difficult to reuse across prompts and models, and managed in isolation. Vision tokens are smaller and reusable across prompts and models, making them a useful additional reuse representation.

## Key Contribution

- Vision-token storage integrated with vLLM and served alongside KV caches.
- Joint capacity management for vision tokens and KV caches.
- A per-request decision between fetching KV state and recomputing from vision tokens.
- Evaluation on four video workloads.

## Technical Approach

TokenBox keeps reusable vision tokens in the same serving framework as KV caches. It divides storage capacity between the two representations as demand changes. When a request arrives, the system fetches the KV caches that are available and recomputes the others from vision tokens instead of recomputing all vision processing from scratch.

## Procedure

1. Integrate TokenBox with the vLLM serving stack.
2. Store vision tokens alongside the corresponding KV-cache state.
3. Manage vision-token and KV-cache capacity jointly as the workload shifts.
4. For each request, choose KV fetching or vision-token-based recomputation according to cache availability.
5. Evaluate time to first token, goodput, hit rate, and storage use on representative video workloads.

## Results

- Mean time to first token decreases by up to 45.6%.
- Goodput reaches up to 1.9× that of the best baseline.
- The same hit rate is achieved with up to 7× less storage capacity.
- Results are reported for four video workloads.

## Relevance to Our Domain

This is directly relevant to LLM and VLM serving. It offers a concrete cache-design pattern for multimodal workloads where vision representations can be reused across requests instead of being recomputed.

## References

- Paper: https://arxiv.org/abs/2612.40534
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.40534?fields=title,citationCount,year
