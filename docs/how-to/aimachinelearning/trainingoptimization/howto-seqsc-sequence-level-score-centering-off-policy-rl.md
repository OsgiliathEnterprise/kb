---
title: Sequence-Level Score Centering Stabilizes Off-Policy LLM Reinforcement Learning
diataxis: How-to Guide
domain: ai-machine-learning
topic: training-optimization
source: 'arXiv: Sequence-Level Score Centering Stabilizes Off-Policy LLM Reinforcement
  Learning (arXiv:2612.02448)'
source_url: https://arxiv.org/abs/2612.02448
date: 2026-12-02
keywords:
- knowledge-base
- training-optimization
- ai-machine-learning
- how-to
---
# Sequence-Level Score Centering Stabilizes Off-Policy LLM Reinforcement Learning

**Authors:** Ruixiang Zhang (cs.LG, submitted 2026-12-01)

## Overview

LLM RL pipelines rarely run rollouts and training on identical kernels, dtypes, or engines — the numeric mismatch between sampler and trainer injects drift into policy gradients. Token-level score centering (SC) has been the standard fix for token-level algorithms, but sequence-level methods (which weight an entire response with one bounded importance ratio) still drift under SC. This paper closes that gap with **SeqSC**, a drop-in centering rule that makes off-policy sequence-level RL exact for any policy and sampler — and enables MoE post-training without routing replay.

## Problem Statement

- Rollout engine ≠ training engine (quantization, numerics, batching) ⇒ per-token log-prob mismatches bias the gradient estimate.
- Token-level SC cancels this drift by subtracting each step's expected score under the sampler — but only for token-level algorithms.
- Sequence-level RL (Seq-TIS, GSPO, TOPR) weights the whole response with a single bounded ratio; that design removes routing replay from MoE training, which is valuable. However, every token's mismatch still shifts the shared sequence ratio, so token-level SC leaves **substantial residual drift**.

## Key Contribution

- **SeqSC (sequence-level score centering):** subtract each token's *expected weighted* score instead of its raw expected score, cancelling drift for sequence-level objectives.
- **Closed-form expected weights:** replacing post-hoc bounds with optional stopping on a mean-one running ratio keeps the expected importance weights in closed form at every prefix — centering is exact for any policy and sampler, no re-derivation per algorithm needed.
- A unified treatment across three different sequence-level methods rather than a single bespoke fix.

## Technical Approach (how to apply it)

1. Pick your sequence-level method (Seq-TIS, GSPO, or TOPR — the paper validates all three).
2. Maintain the mean-one running importance ratio over the response prefix; by optional stopping its expectation stays closed-form at every position.
3. At each token, center the contribution using the expected *weighted* score (weight × score) rather than the plain expected score.
4. No routing replay required — the bounded sequence ratio is what makes MoE training stable, and SeqSC preserves that property while removing the drift it leaves behind.

## Results

- Qwen3 models from **4B to 30B** trained with **zero collapses** under quantized, noisy, and stale samplers.
- Across 15 mismatch settings, mean evaluation accuracy vs token-level SC: **+14.6 pts (Seq-TIS), +12.7 pts (GSPO), +6.6 pts (TOPR)**.
- On Qwen3-30B-A3B **without routing replay**: highest evaluation accuracy of the compared setups, and roughly **half the training steps** needed to match SC — at no extra per-step cost.

## Relevance to Our Domain

This is a practical recipe for anyone running off-policy LLM RL with mismatched inference/training stacks (the common case in production: FP8/INT8 rollout engines, stale async samplers). The two takeaways transfer beyond this paper: (1) centering must match the *level* of your importance weighting — token vs sequence — and (2) optional stopping on a mean-one running ratio is a general device for keeping expected weights closed-form. Pairs naturally with the GRPO/D-GRPO/DAPO variance analysis in this topic.

## References

- Paper: https://arxiv.org/abs/2612.02448 (submitted 2026-12-01, cs.LG)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.02448?fields=citationCount,year
- Related: [[explanation-group-standard-deviation-identity-grpo-drgrpo-dapo]] — variance structure of group-based RL objectives
- Related: [[explanation-arc-adaptive-rollout-control-llm-rl]] — controlling rollout behavior in LLM RL
