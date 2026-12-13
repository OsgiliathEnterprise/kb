---
title: 'PocketRL: Training a 7B Language Model with Reinforcement Learning on One
  RTX 5090'
diataxis: How-to Guide
domain: ai-machine-learning
topic: training-optimization
source: 'arXiv: PocketRL: Training a 7B Language Model with Reinforcement Learning
  on One (arXiv:2611.37942)'
source_url: https://arxiv.org/abs/2611.37942
date: 2026-11-30
keywords:
- knowledge-base
- training-optimization
- ai-machine-learning
- how-to
---
# PocketRL: Training a 7B Language Model with Reinforcement Learning on One RTX 5090

## Overview

PocketRL is an open-source, memory-efficient RLVR (reinforcement learning with verifiable rewards) code base that trains a **7B model on a single RTX 5090** and a **27B model on four such GPUs — without CPU offloading**. The headline result: a competitive 7B post-trained in **under 8 hours for $4.71**, less than 9% of the cost of training comparable models. Two techniques do the work: ActGRA (activation-fitted gradient projection) and 16-bit weights augmented with a half-byte rounding-error channel.

**Authors/venue**: Stephen Chung, Wenyu Du. arXiv:2611.37942, 27 Nov 2026, cs.LG/cs.CL (20 pages). Project page: https://dualverse-ai.github.io/pocketrl/ — part of the Autonomous Research Program (https://dualverse.ai/auto_research).

## Problem Statement

RLVR is now the standard post-training recipe for LLMs, but its memory footprint makes it expensive: rollout and training states plus optimizer state push 7B-scale RLVR well beyond a single consumer GPU, so research iterations cost datacenter money. Memory use — not compute — is the binding constraint.

## How PocketRL Works (the two techniques)

1. **ActGRA — activation-fitted gradient projection.** Project each layer's gradient *and optimizer state* onto a small basis fitted to that layer's input activations via QR factorization. The key claim over prior low-rank/random-projection approaches: a basis fitted to the layer's own activations retains far more of the gradient than a random projection of the same rank, so the compression is near-lossless for the parts of the update that matter.
2. **16-bit weights + half-byte rounding-error channel.** Train with 16-bit weights while carrying an extra **0.5 byte per weight that stores the rounding error** of the quantization. This prevents small RL updates from being swallowed by quantization noise (the classic "updates vanish" failure of low-precision training). The same 16-bit weights are then used for inference, saving memory again on the rollout side.

Combined effect: **84% reduction in training memory** for a 7B model.

## Results / Cost Table

| Configuration | Result |
|---------------|--------|
| 7B model, 1× RTX 5090 | Competitive model in **&lt; 8 h**, **$4.71** (&lt; 9% of comparable training cost) |
| 27B model, 4× RTX 5090 | Trains without CPU offloading; step cost reduced **> 77%** vs similar code bases |
| Memory (7B) | **−84%** vs standard RLVR |

## Relevance to Our Domain

This is the most concrete "how to do frontier-style post-training on hardware you can buy" recipe in our training-optimization topic. The two techniques are independently reusable: ActGRA's insight — *fit the projection basis to the layer's activations instead of projecting randomly* — applies to any gradient-compression scheme, and the rounding-error channel is a cheap fix for anyone who has seen 16-bit fine-tuning silently discard small updates. It also lowers the barrier for RLVR experimentation in our own ML-Ops workflows: sub-$5 research iterations change how often you can test reward designs before committing to datacenter runs.

## References

- Paper: https://arxiv.org/abs/2611.37942
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.37942
- Project page: https://dualverse-ai.github.io/pocketrl/
