---
title: Sampling a Language Model by Perturbing Its Weights — Weight-Space Sampling
  as an Alternative to Token-Space Decoding
diataxis: Explanation
domain: ai-machine-learning
topic: llms-agents
source: 'arXiv: Sampling a Language Model by Perturbing Its Weights (arXiv:2612.27227)'
source_url: https://arxiv.org/abs/2612.27227
date: 2026-12-17
keywords:
- knowledge-base
- llms-agents
- ai-machine-learning
- explanations
---
# Weight-Space Sampling — Choosing Among Nearby Models Instead of Among Tokens

## Overview

Standard decoding samples tokens from a fixed model's output distribution. This paper inverts the picture: **perturb the weights** (add isotropic Gaussian noise), take the *top-1* prediction of each perturbed model, and you get a sampler. The generations behave like those of conventional token-space sampling — which the authors explain via a "top-1 distribution": the frequency with which each token wins the argmax across nearby perturbed models closely matches the original model's temperature-softened token distribution. Sampling is recast as a choice among models, not among tokens.

## Problem / Motivation

Token-space decoding ties stochasticity to the output softmax (temperature, top-k, top-p). The paper asks whether stochasticity can instead come from the parameter space — a question that connects to model-soup/ensemble literature, flat-minima generalization theory, and recent weight-space debugging tools.

## Key Contributions

1. **Equivalence at the token level**: isotropic Gaussian weight perturbations induce a top-1 distribution over tokens matching the base model's sampling distribution at some temperature T.
2. **Perturbation magnitude ↔ temperature**: larger noise magnitudes correspond to higher matched temperatures, so noise scale becomes a *direct, interpretable knob* for stochasticity — no logits manipulation needed.
3. **The correspondence survives at test-time scale**: on code and math benchmarks, test-time-scaling experiments (multiple sampled candidates + selection) reach **similar accuracy to token-space sampling, solving largely the same problems** — the two samplers are not decorrelated novelty engines; they explore a shared solution space.
4. **Parameter-efficient shortcut**: perturbing **only the normalization layers — &lt;0.01% of parameters — recovers most of the variation** of full-model perturbation. This makes weight-space sampling practical at test time (tiny perturbation cost, no logits post-processing).

## Mechanism Detail

For each generation step: draw perturbed weight vectors ε ~ N(0, σ²I), compute the top-1 (greedy) token of the perturbed model, emit it. The empirical distribution of winners across perturbation draws *defines* the effective sampling distribution; σ calibrates its entropy. Restricting ε to LayerNorm/RMSNorm gains-and-biases preserves the effect, suggesting normalization layers are where token-rank flips are cheapest to induce.

## Why It Matters for Serving & Agents

- **New decoding control surface**: stochasticity via weight noise could sidestep logits-processing pipelines (useful for API-constrained or hardware-locked deployments where only forward passes are exposed).
- **Diversity generation** without temperature hacks: cheap candidate generation for best-of-n / test-time-scaling by cloning-and-pertuning tiny parameter subsets.
- **Caveat from the results**: because weight-space sampling solves largely the *same* problems as token-space sampling at matched accuracy, it should not be assumed to add ensemble-style diversity for free — same-problem overlap limits self-consistency gains.
- Connects KB notes on weight-space inspection: perturbing weights is now not just a debugging tool but a *generative* mechanism.

## References

- Paper: https://arxiv.org/abs/2612.27227 (cs.LG / cs.CL)
- Authors: Akshat Gupta, Alexander Lu, Janice May Lin, Marquita Ellis, Leshem Choshen, Gopala Anumanchipalli, Chun-Liang Li
- Related: [[explanation-reference-bench-the-weights-agent-weight-space-debugging]], [[explanation-preregistered-check-weight-edit-vs-thinking-mode]]
