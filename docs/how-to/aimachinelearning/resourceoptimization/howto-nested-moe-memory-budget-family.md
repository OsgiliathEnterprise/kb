---
title: 'Nested-MoE: Learning a Model Family Across Memory Budgets from One Pretrained
  MoE'
diataxis: How-to Guide
domain: ai-machine-learning
topic: resource-optimization
source: 'arXiv: Nested-MoE: Learning a Model Family Across Memory Budgets from One
  Pretrained MoE (arXiv:2612.37744)'
source_url: https://arxiv.org/abs/2612.37744
date: '2026-12-23'
keywords:
- knowledge-base
- resource-optimization
- ai-machine-learning
- how-to
---
# Nested-MoE: A Nested Family of MoE Models Across Memory Budgets

## Overview

Nested-MoE addresses a deployment problem for mixture-of-experts (MoE) models: the experts used at inference are sparse, but the routed expert weights still occupy memory. A single checkpoint therefore cannot easily serve several memory budgets without retraining or maintaining separate models. The paper proposes a two-stage procedure that turns one pretrained MoE into a strictly nested collection of smaller sub-models, using intact-expert removal followed by verifier-protected joint distillation.

## Problem Statement

Training a separate checkpoint for each capacity tier multiplies storage cost. Width-sliced supernets can distort pretrained projections, one-shot pruning can break reasoning behavior, and ordinary joint distillation can damage predictions that the smaller model would otherwise get right. The authors' goal is to preserve a pretrained model family across memory boundaries without losing the useful reasoning closure of the original checkpoint.

## Key Contribution

- Recalibrated backward expert ordering removes whole experts across memory boundaries, using signed cross-expert interactions, refreshed layer inputs, and ending-position retention.
- Verifier-protected joint distillation trains pairs of sub-models on the same offline teacher responses.
- When the smaller sub-model passes verification, direct weight gradients to the larger sub-model on overlapping routed experts are blocked for that prompt.
- The resulting sub-models are nested rather than independent checkpoints, and the authors release code and model weights.

## Technical Approach

The method has two coupled stages. First, expert ordering determines which intact experts are removed as the memory budget decreases. Second, paired sub-models are distilled while a verifier gates gradient interference on shared experts. This is a How-to note because the contribution is an actionable training procedure with a public implementation, not merely a conceptual observation.

## Results

The abstract reports evaluation across seven multimodal MoE backbones from Qwen, GLM, and DeepSeek families and nine benchmarks. After recovery, Nested-MoE exceeds width-sliced supernets by 10–36 points and surpasses Sandwich KD on six models. Two examples at half capacity are:

- Qwen3.5-35B-A3B retains 97.1% of teacher accuracy with 45.9% less BF16 weight memory.
- DeepSeek-V4.1-Flash retains 98.4% of teacher accuracy with 134.5 GiB (28.8%) less memory.

These are results reported by the paper; they should not be treated as universal guarantees for other architectures or workloads.

## Relevance to Our Domain

This note belongs with model and resource optimization because the central trade-off is accuracy versus resident expert weights. It is useful when planning multi-tier MoE serving or when a deployment must support several memory limits from one artifact.

## References

- Paper: https://arxiv.org/abs/2612.37744
- Code: https://github.com/Transl9/Nested-MoE
- Project page: https://transl9.github.io/Nested-MoE/
- Models: https://huggingface.co/collections/Transl/nested-moe
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.37744
