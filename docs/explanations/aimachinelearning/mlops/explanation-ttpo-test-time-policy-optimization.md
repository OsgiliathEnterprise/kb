---
title: TTPO — Test-Time Policy Optimization for Label-Free LLM Reasoning
diataxis: Explanation
domain: ai-machine-learning
topic: ml-ops
source: arXiv
source_url: https://arxiv.org/abs/2608.27448
date: 2026-08-27
keywords:
- knowledge-base
- ml-ops
- ai-machine-learning
- explanations
---
# TTPO — Test-Time Policy Optimization for Label-Free LLM Reasoning

## Overview

TTPO (Test-Time Policy Optimization) is a label-free post-training method that lets LLMs improve at mathematical reasoning *at test time* without ground-truth labels. It builds on the observation that majority-vote pseudo-labels are fragile — an incorrect vote corrupts the teacher signal and misleads every token — but that this failure mode is **asymmetric**: rollouts that disagree with the pseudo-label tend to be wrong regardless of whether the vote itself was correct. TTPO exploits exactly that asymmetry: it distills *agreeing* rollouts via on-policy self-distillation (OPSD) while penalizing *disagreeing* rollouts with grouped RL, so both branches stay well-grounded even when pseudo-labels are frequently wrong.

## Problem Statement

- Recent post-training methods (RL, On-Policy Self-Distillation / OPSD) drive rapid progress in math reasoning but rely on ground-truth labels — which precludes test-time training (TTT), where no labels exist
- The natural substitute — majority-vote pseudo-labels — is fragile: a single incorrect vote corrupts the teacher and misleads every token it supervises
- Naive self-training with noisy pseudo-labels therefore collapses or degrades

## Key Contribution

- **Asymmetry insight**: disagreement with the pseudo-label is a reliable error signal even when the label itself may be wrong — rollouts that disagree are typically wrong either way. This makes majority-vote routing usable as a *routing* mechanism despite label noise
- **TTPO objective** (two branches, token-level refined):
  - *Agreeing rollouts* → distilled via OPSD; distillation down-weights already-converged positions
  - *Disagreeing rollouts* → penalized with grouped RL; RL penalizes only confident errors
- **Self-improving supervision**: as the model improves, majority votes become more reliable, so self-supervision tightens over time — a positive feedback loop without any labels

## Technical Approach

1. Sample multiple rollouts per problem at test time
2. Compute the majority vote → pseudo-label (no ground truth needed)
3. **Route each rollout**: agrees with vote → OPSD distillation branch; disagrees → grouped RL penalty branch
4. **Token-level selection** refines both branches: skip already-converged positions in distillation; penalize only confident errors in the RL branch
5. Update policy; repeat — improving model ⇒ better votes ⇒ tighter supervision

## Results

- Matches label-supervised OPSD on five competition-level math benchmarks — with zero labels
- Raises Qwen3-1.7B from **38.0% → 45.2%** under test-time training
- Without thinking mode: gains of **+25.2% to +36.4%** across settings
- Strong cross-task generalization beyond the trained domain

## Relevance to Our Domain

Important for ML-Ops teams considering label-free improvement loops:

- **The asymmetry is the transferable idea**: when your self-generated labels are noisy, don't treat agreement/disagreement symmetrically — disagreement is a safer signal than agreement. This applies broadly to any pseudo-label pipeline (data annotation, RLVR reward proxies)
- **Test-time training as an ops capability**: TTPO makes TTT practical for reasoning models, which changes deployment math — you can ship a base model and let it adapt at inference time on domains where labels are unavailable
- Cross-links: sits alongside our GRPO/DAPO identity note (training-side RLVR analysis) and the RLM parallelism reference (cost side of RL post-training); TTPO addresses the *label availability* axis those don't cover

## References

- Paper: https://arxiv.org/abs/2608.27448
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2608.27448
