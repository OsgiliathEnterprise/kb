---
title: 'Learning to Surpass: Training Tool-Using Agents with Anchored Feedback'
diataxis: How-to Guide
domain: ai-machine-learning
topic: agent-training
source: 'arXiv: Learning to Surpass: Training Tool-Using Agents with Anchored Feedback
  (arXiv:2612.36912)'
source_url: https://arxiv.org/abs/2612.36912
date: 2026-12-23
keywords:
- knowledge-base
- agent-training
- ai-machine-learning
- how-to
---
# Learning to Surpass — Anchored Comparative Feedback

## Overview

This paper trains tool-using planning agents to **surpass a reference plan**, rather than imitate it. The reference becomes an anchor for comparative LLM feedback, while hard constraints remain mandatory. The method, anchored GRPO, is evaluated on TripTailor and generalizes to held-out TravelPlanner.

## Problem Statement

High-quality demonstrations for planning often provide only final outcomes, without the intermediate tool traces. Imputing traces and applying imitation learning is indirect and structurally limited to matching the reference. It also gives the agent little opportunity to exceed the reference.

## Key Contribution

- Introduces anchored comparative feedback as a training signal for tool-using agents.
- Uses an anchor as a stable optimization target instead of treating it as the sole behavior to copy.
- Compares identically rendered plans to reduce surface-level judge biases.
- Combines comparative feedback with anchored GRPO while satisfying hard constraints.

## Technical Approach

At a high level:

1. Keep a reference plan as the anchor rather than imputing a full trace for imitation.
2. Render candidate and anchor plans consistently, then compare them with an LLM judge under hard constraints.
3. Use the comparative signal in anchored GRPO so the policy can learn to exceed the anchor.
4. Evaluate robustness across judge families, rubrics, and a held-out reward model.

The abstract does not specify optimizer settings or judge prompts; those must be taken from the paper.

## Results

- On TripTailor, anchored GRPO reaches **80.1% final success**, compared with **43.7% for imitation learning on imputed traces**.
- Gains appear in both constraint satisfaction and LLM-judged preference and persist across judge families, rubrics, and a held-out reward model.
- The paper reports a **fivefold improvement** on held-out TravelPlanner, indicating transfer beyond TripTailor.

## Relevance to Our Domain

This is a concrete agent-training method for outcome-only supervision. It is especially relevant when demonstrations are expensive to trace but comparative judgment and hard constraints are available.

## References

- Paper: https://arxiv.org/abs/2612.36912
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.36912
