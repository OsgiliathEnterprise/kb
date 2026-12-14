---
title: 'Windowed-MTP: Optimizing Speculative Decoding at Million-Token Context Lengths'
diataxis: How-to Guide
domain: ai-machine-learning
topic: ml-ops
source: arXiv
source_url: https://arxiv.org/abs/2607.21535
date: 2026-07-23
keywords:
- knowledge-base
- ml-ops
- ai-machine-learning
- how-to
---
# Windowed-MTP: Removing the Full-Context Draft-KV Tax at Million-Token Context

## Overview

Windowed-MTP is a training-free, drop-in optimization technique that makes speculative decoding viable at million-token context lengths. Speculative decoding — where a cheap draft model proposes tokens that a larger target model verifies in parallel — is a standard acceleration method for autoregressive LLM generation. However, at very long contexts (1M+ tokens), the draft model's attention over the full KV cache becomes the dominant cost, negating the speedup that speculation is supposed to provide. Windowed-MTP applies a sliding-window attention mechanism to the draft head only, reducing KV cache reads by ~99% while preserving the target model's output distribution exactly.

## Problem Statement

Frontier LLMs increasingly ship with built-in Multi-Token-Prediction (MTP/NEXTN) draft heads designed to accelerate generation through speculative decoding. These draft heads assume they are "negligibly cheap" compared to the target model. At short contexts, this assumption holds. At million-token contexts, it breaks catastrophically:

- The MTP draft head runs full attention over the entire KV cache at every draft step
- KV cache read cost grows linearly with context length
- The draft cost *dominates* total inference cost — precisely where speculation matters most
- Deep native drafts can become net-negative (slower than no speculation at all)
- The problem worsens under hybrid/linear-attention targets where verification is cheaper, leaving the draft's expensive full-attention read fully exposed

## Key Contribution

- **Training-free optimization**: No fine-tuning or retraining required — works as a drop-in modification to existing speculative decoding pipelines
- **Lossless by construction**: The full-attention target model still decides every accepted token, so windowing changes only which tokens are *proposed*, never which are *accepted*
- **Constant KV working set**: Binds the draft's attention to a sliding window plus attention sink, dropping ~99% of KV entries at 1M context
- **Memory reclamation**: Unread draft KV cache (7.7-11% of total at 1M) is reclaimed via a compact ring buffer with zero quality cost
- **Validated across architecture families**: Tested on Qwen GDN-MoE 35B/122B and Mamba2-hybrid NoPE 120B

## Technical Approach

The method adapts the StreamingLLM "sliding window + attention sink" pattern specifically to the draft head's attention mechanism:

1. **Window the draft's attention**: Instead of attending over the full KV cache, the draft head attends only over a sliding window of recent tokens plus a small set of "attention sink" tokens (preserving global context signals)
2. **Leave verification untouched**: The target model's full-attention verification path remains unchanged, guaranteeing output distribution preservation
3. **Ring buffer for draft KV**: The draft's unread KV entries are managed in a compact ring buffer, reclaiming memory without affecting acceptance rates

The key insight is that the draft head only needs to *propose* plausible tokens — it doesn't need perfect global context because the target model will filter out bad proposals anyway. Windowing the draft is therefore safe by construction.

## Results

| Architecture | Context | Per-Step Cost Reduction |
|-------------|---------|----------------------|
| Qwen GDN-MoE 35B | 1M tokens | +28% |
| Qwen GDN-MoE 122B | 1M tokens | +35% |
| Mamba2-hybrid NoPE 120B | 1M tokens | +44% |

The improvement margin is input-invariant and widens with context length. End-to-end decode latency improves proportionally since per-token latency equals per-step cost divided by acceptance length.

## Relevance to Our Domain

This is a directly actionable optimization for anyone deploying long-context LLMs with speculative decoding. The technique is training-free and architecture-agnostic, making it immediately applicable to production serving stacks (SGLang, vLLM, etc.). As context windows continue to grow past 1M tokens, this optimization becomes increasingly valuable.

## References

- Paper: https://arxiv.org/abs/2607.21535
- PDF: https://arxiv.org/pdf/2607.21535
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2607.21535
