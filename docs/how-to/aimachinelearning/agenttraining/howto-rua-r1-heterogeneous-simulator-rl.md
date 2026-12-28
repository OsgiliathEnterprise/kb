---
title: 'RUA-R1: Scaling Reinforcement Learning across Heterogeneous Simulators for
  Robot-Use Agents'
diataxis: How-to Guide
domain: ai-machine-learning
topic: agent-training
source: 'arXiv: RUA-R1: Scaling Reinforcement Learning across Heterogeneous Simulators
  for Robot-Use Agents (arXiv:2612.41437)'
source_url: https://arxiv.org/abs/2612.41437
date: 2026-12-27
keywords:
- knowledge-base
- agent-training
- ai-machine-learning
- how-to
---
# RUA-R1: Scaling Reinforcement Learning across Heterogeneous Simulators for Robot-Use Agents

## Overview
RUA-R1 shows how a vision-language model can be trained entirely through online reinforcement learning across many simulators, physics engines, and robot embodiments. The work joins agent training with rollout infrastructure: perception and action representations support cross-embodiment exploration, while asynchronous optimization and a frontier curriculum help learning continue as the task distribution grows.

## Problem Statement
Training in one simulator provides a narrow physical model. Adding simulator diversity can improve generalization, but it also makes exploration and optimization harder when appearance, dynamics, and embodiments differ. A further systems problem is that episodes have very different durations, so synchronous rollout collection can idle some workers or distort the training mix.

## Key Contribution
- **RUA-R1**: an agent initialized from Qwen3.8-27B and trained by online RL alone on 13,890 scenarios spanning seven simulators, five physics engines, and ten robot embodiments.
- **RUA-Harness**: 3D geometric perception, action chunking, and a shared coordinate frame for cross-embodiment exploration.
- **RUA-Infra**: asynchronous rollout balancing despite an approximately 20× skew in episode duration.
- **DAGPO**: decoupled asynchronous group policy optimization combined with a progressive frontier curriculum.
- A central empirical finding: broader simulator and task coverage, paired with frontier sampling, sustains generalization gains where uniform training in fixed domains plateaus.

## Procedure / Implementation Path
1. Start from Qwen3.8-27B and use online RL rather than teacher demonstrations.
2. Train across the heterogeneous scenario set, using the shared coordinate frame and 3D geometric perception to make exploration transfer across embodiments.
3. Use action chunking to make actions reusable at the scale of the training workload.
4. Balance asynchronous rollouts so workers with different episode durations remain productively scheduled.
5. Apply DAGPO with asynchronous optimization and progressive frontier sampling, then evaluate transfer on the reported simulation benchmarks and physical platforms.

## Results
- Average success of **80.0%** across LIBERO, LIBERO-PRO, RoboLab-120, and RoboTwin 2.0, **+60.1 percentage points** over the Qwen3.8-27B starting point.
- **89.0%** on LIBERO and **88.3%** on zero-shot LIBERO-PRO.
- Zero-shot transfer to four single- and dual-arm physical robot platforms, with paired trials described as matching GPT-6 Astra and up to **3.1× end-to-end speedup**.
- General multimodal, mathematics, and coding capabilities were reported as preserved.

## Relevance to Our Domain
This is a useful reference for agentic RL system design: model quality and rollout infrastructure are coupled. The important lesson is not merely “train on more simulators,” but to combine embodiment-invariant representations, duration-aware asynchronous execution, and curriculum pressure as interaction scale increases.

## References
- Paper: https://arxiv.org/abs/2612.41437
- Project: https://rua-r1.github.io
- Code: https://github.com/RLinf/RLinf/tree/reproduce/rua-r1
- Model: https://huggingface.co/RLinf/RUA-R1
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.41437 (citation count unavailable; HTTP 403 after retry)
