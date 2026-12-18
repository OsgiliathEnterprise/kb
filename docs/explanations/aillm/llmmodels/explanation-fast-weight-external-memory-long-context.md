---
title: Fast Weight External Memory — Test-Time Neural Memory for Fixed-Window LMs
diataxis: Explanation
domain: AI-LLM
topic: llm-models
source: arXiv
source_url: https://arxiv.org/abs/2612.27029
date: 2026-12-17
keywords:
- knowledge-base
- llm-models
- AI-LLM
- explanations
---
# Fast Weight External Memory — Test-Time Neural Memory for Fixed-Window LMs

## Overview
Pretrained language models store vast world knowledge in their weights but cannot form new memories or learn continually at inference. This paper augments a frozen pretrained LM with an **external neural memory maintained by fast weight programming**: associative storage whose contents are written at test time by a Hebbian-style outer-product rule rather than by gradient descent. On long-context benchmarks the augmented fixed-window model can recall information that has already been evicted from its attention window, across long horizons, while keeping inference at constant memory and requiring **no test-time gradients**. Code and weights are openly released.

## Problem Statement
- Parameter-stored knowledge is frozen after training; continual learning from experience would require retraining or fine-tuning.
- Extending the attention window solves recall of recent context but costs grow with sequence length (KV-cache pressure at serving time).
- Compressing context into a fixed latent state bounds cost but typically loses exact recallability of evicted content.
- Test-time learning via gradient updates on the fly is computationally impractical for serving.

## Key Contribution
- **FWEM (Fast Weight External Memory)**: an external neural memory module attached to a pretrained LM, updated via fast weight programming (closed-form associative writes) instead of backpropagation.
- Enables **fixed-window** LMs to recall information evicted from the attention window over long horizons — i.e., memory capacity decoupled from window size.
- **Constant-memory inference**: no KV-cache growth with context length, and no optimizer state at test time.
- Open release of code and trained weights (github.com/sdkyuanpanda/FWEM), making the approach reproducible and directly comparable.

## Technical Approach
Fast weight programming stores key–value associations as low-rank outer products accumulated in a matrix-shaped memory: reading is a content-addressed query against that matrix. The pretrained LM's own projections supply the key/value map, so the memory is "programmed" by the same activations that would otherwise fill a KV cache — but as a *fixed-size* associative store rather than a growing cache. Writes and reads are closed-form linear-algebra operations, which is why no test-time gradients or optimizer steps are needed; the model stays frozen and the memory evolves purely from the input stream.

## Results
- On long-context benchmarks, FWEM lets fixed-window models recover evicted content across long horizons where the unaugmented window cannot.
- Inference stays constant-memory, positioning it between full attention (exact but quadratic/growing) and fixed parametric compression (bounded but lossy).

## Relevance to Our Domain
Fast-weight/linear-attention memories are one of the main alternatives to the ever-growing KV cache that dominates LLM serving cost (HBM capacity, KV transfer between prefill and decode workers). A frozen model plus a constant-size associative memory changes the serving math: no KV pagination, no prefix-cache eviction storms, predictable per-request memory. For agent platforms it is also a lightweight continual-learning primitive — session-level "memory" without retraining — relevant to the KB's LLM-serving and agent-memory coverage.

## References
- Paper: https://arxiv.org/abs/2612.27029 (cs.CL, cs.AI; submitted 2026-12-16)
- Code & weights: https://github.com/sdkyuanpanda/FWEM
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.27029?fields=title,citationCount,year
