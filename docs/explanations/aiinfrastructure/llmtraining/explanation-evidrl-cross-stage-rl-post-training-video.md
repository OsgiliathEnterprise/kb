---
title: EVidRL — Redundancy-Aware Execution for Long-Video RL Post-Training
diataxis: Explanation
domain: ai-infrastructure
topic: llm-training
source: arXiv (2612.29397)
source_url: https://arxiv.org/abs/2612.29397
date: 2026-12-25
keywords:
- knowledge-base
- llm-training
- ai-infrastructure
- explanations
---
# EVidRL: Efficient Long-Video Reinforcement Learning through Cross-Stage Execution Orchestration

## Overview

EVidRL studies the computational redundancy that arises when GRPO-style reinforcement learning is applied to long videos. Multiple trajectories can share visual prompts, while computation is repeated across training, rollout execution and inference replicas. The paper presents an execution framework intended to reuse work across those stages rather than treating each stage as an isolated job.

## Problem Statement

Long-video reinforcement learning is expensive because visual features, prompts and prefix states are reused repeatedly. Existing pipelines do not provide one unified mechanism for sharing that computation across training trajectories, execution engines and inference replicas. This makes wall-clock cost grow with the amount of repeated visual work.

## Key Contribution

The paper combines three techniques:

- **Distributed shared-prefix training** designed for compressed attention under context parallelism.
- **Cross-engine visual-feature reuse** between rollout generation and training.
- **Prompt-affinity routing** to reuse visual features and prefix KV caches when prompts are related.

Together, these techniques coordinate computation reuse throughout the RL pipeline instead of relying only on a single cache or a single training engine.

## Technical Approach

EVidRL connects the training and execution sides of the pipeline. Shared-prefix training is adapted to the attention implementation used with context parallelism, visual features can be reused across engines, and prompt affinity determines where related prompts can share prefix state. The objective is to reduce redundant computation while preserving the training rollout semantics.

## Results

The paper evaluates a 305B-scale DeepSeek-V4-Flash-Vision model under two experimental configurations. It reports end-to-end speedups of **2.94×** and **2.90×** over a **verl 0.9.1** baseline. These are the results stated in the abstract; the note does not infer additional benchmark claims.

## Relevance to Our Domain

The reusable computation patterns are relevant to GPU-backed RL and serving systems: prefix state, visual features and prompt-related work can be shared across rollout, training and inference components. The reported speedups provide a concrete reference for evaluating similar orchestration designs.

## References

- Paper: https://arxiv.org/abs/2612.29397 — *EVidRL: Efficient Long-Video Reinforcement Learning through Cross-Stage Execution Orchestration*.
- DOI: https://doi.org/10.48550/arXiv.2612.29397
