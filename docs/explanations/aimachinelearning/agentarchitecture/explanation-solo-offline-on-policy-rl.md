---
title: 'SOLO: Self-Supervised On-Policy RL from Offline Agent Interactions'
diataxis: Explanation
domain: ai-machine-learning
topic: agent-architecture
source: 'arXiv: SOLO: Self-Supervised On-Policy RL from Offline Agent Interactions
  (arXiv:2612.31328)'
source_url: https://arxiv.org/abs/2612.31328
date: 2026-12-22
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- explanations
---
# SOLO: Self-Supervised On-Policy RL from Offline Agent Interactions

**Authors:** Ethan Mendes , Syrine Belakaria , Alan Ritter , Jennifer Neville , Jihoon Tack

## Overview

SOLO is a framework for **on-policy reinforcement learning from offline agent trajectories**, without building or simulating new RL environments. Its key idea is to convert recorded interactions into self-supervised tasks that teach the policy to reason about how actions play out in the environment. Plausible alternative actions or observations replace random ones, and the policy is rewarded for identifying them in a single response.

## Problem Statement

- Online RL for LLM agents often requires environment simulators that faithfully reproduce real workflows.
- Building and maintaining those environments is a bottleneck.
- Behavior cloning can learn from recorded trajectories but does not provide the same on-policy update or sequential-learning behavior.

## Key Contribution

- A way to turn **offline trajectories into self-supervised tasks**.
- Training signals based on identifying plausible alternative actions or observations.
- On-policy learning **without constructing a new environment simulator**.
- An effective initialization for subsequent online RL.

## Technical Approach

1. Start with recorded agent interactions.
2. Replace random actions or observations with plausible alternatives.
3. Define a self-supervised task in which the policy must identify those alternatives in one response.
4. Use the resulting reward to update the policy on-policy.
5. Evaluate generalization, transfer to a new task in the same environment and sequential learning across domains.

## Results

- SOLO outperformed **behavior cloning and world-modeling baselines** on the evaluated agent benchmarks.
- It achieved large gains on tasks harder than those seen during training.
- It transferred to a new task in the same environment where behavior cloning collapsed, suggesting that reasoning about environment dynamics supports generalization beyond training data.
- Because SOLO is on-policy, it avoided the forgetting observed with behavior cloning when learning new domains sequentially.

## Relevance to Our Domain

SOLO is relevant to agent training because it addresses the environment-simulation bottleneck directly. The conceptual contribution is to derive learning tasks from recorded interactions while retaining an on-policy objective, rather than treating offline trajectories only as supervised examples.

## References

- Paper: https://arxiv.org/abs/2612.31328
- PDF: https://arxiv.org/pdf/2612.31328
- DOI: https://doi.org/10.48550/arXiv.2612.31328 — submitted 18 Dec 2026; subjects cs.LG, cs.AI and cs.CL.
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.31328
