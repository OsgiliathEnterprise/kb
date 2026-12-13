---
title: 'Shorter Sequences, Faster Models: Sequence Length Compression as a Stackable
  Primitive for LLM Training and Inference — Compressing the Token Stream Natively'
diataxis: Explanation
domain: ai-machine-learning
topic: training-optimization
source: 'arXiv: Shorter Sequences, Faster Models: Sequence Length Compression as a
  Stackable (arXiv:2612.02368)'
source_url: https://arxiv.org/abs/2612.02368
date: 2026-12-02
keywords:
- knowledge-base
- training-optimization
- ai-machine-learning
- explanations
---
# Shorter Sequences, Faster Models: Sequence Length Compression as a Stackable Primitive for LLM Training and Inference — Compressing the Token Stream Natively

## Overview

Existing efficiency techniques for decoder-only LLMs make per-token attention cheaper — smaller KV caches, restricted receptive fields, replaced attention operators — but they all leave the *number of tokens flowing through the network* unchanged. Feed-forward layers and token-wise projections still scale with full sequence length, so does most of the attention cost. This paper proposes compressing the token stream itself: a single normalization-projection module between the embedding layer and an otherwise unmodified transformer trunk lets a decoder-only LLM operate natively on compressed sequences, including its own generated tokens.

## Problem Statement

Every mainstream efficiency method reduces per-token cost but not sequence length. Since FFN blocks, projections, and attention all scale with the number of positions processed, a whole class of compute remains untouched. Prior approaches to shortening sequences pay elsewhere: they require restructured generation, separate decoders, or post-hoc compression applied to a frozen model — none of which integrate cleanly into standard pretraining and inference stacks.

## Key Contribution

- The claim that **sequence length is a trainable property of the model**: compressing it shortens every part of the network at once, not just attention.
- A minimal architectural insertion — one normalization-projection module between embeddings and the trunk — suffices for native compressed-sequence pretraining; the transformer itself is unmodified.
- A training construction that covers every autoregressive decoding state exactly once, eliminating the train/inference mismatch that plagues other compression schemes.
- No hyperparameters beyond a single compression factor X.

## Technical Approach

The module maps the full token sequence into a compressed representation before it enters the trunk; the model learns to predict and consume this compressed form during pretraining, so at inference time both prefill (shorter input) and decode (shorter context) operate on fewer positions. Because the training construction enumerates exactly the decoding states the model will encounter, there is no distribution gap between what was trained and what is served — a common failure mode of post-hoc or separately-trained compressors.

## Results (reference figures)

- Controlled experiments from 79M to 537M parameters, with throughput measured up to 7B parameters.
- Quality approaches parity with the uncompressed baseline as models grow: near parity at 2× compression and 537M parameters.
- Compression accelerates prefill, decode, *and* training simultaneously.
- Stacks multiplicatively with grouped-query attention (GQA): prefill speedup approaches X² at 1M context, with no new inference kernels required.

## Relevance to Our Domain

This is a composable efficiency primitive for both training and serving: unlike KV-cache tricks or sparse-attention schemes (see the KB's DexAttention/XM-Sparse notes), it reduces the token count itself, so it multiplies with GQA and other per-token optimizations. The "no new kernels" property matters operationally — the speedup comes from shorter sequences through existing optimized paths rather than bespoke inference-engine work.

## References

- Paper: https://arxiv.org/abs/2612.02368
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.02368
- Authors: Marc Neumann (published 2026-12-01; 31 pages, 7 figures)
