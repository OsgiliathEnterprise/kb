---
title: TraceCraft — Synthesizing and Verifying Agent Trajectories in Executable Environments
diataxis: How-to Guide
domain: ai-machine-learning
topic: agent-training
source: 'arXiv: TraceCraft: Synthesizing and Verifying Agent Trajectories in Executable
  Environments (arXiv:2612.40269)'
source_url: https://arxiv.org/abs/2612.40269
date: '2026-12-25'
keywords:
- knowledge-base
- agent-training
- ai-machine-learning
- how-to
---
# TraceCraft — Synthesizing and Verifying Agent Trajectories in Executable Environments

**Authors:** Xingshan Zeng, Haiwei Xue, Jinbin Fu, and collaborators  
**Subjects:** cs.AI, cs.CL

## Overview

TraceCraft is a modular pipeline for creating supervised training data for tool-using agents. It generates multi-turn trajectories in executable environments and applies several layers of quality control before the data are used for fine-tuning.

## Problem Statement

Reliable agent training requires more than a final successful answer. Task feasibility depends on the initial environment state and domain policies, and a successful trajectory can still contain incorrect intermediate actions. The paper therefore focuses on executable interaction, adaptive user simulation, and fine-grained verification of the resulting supervision.

## Key Contribution

- Composes scenarios from available capabilities, user profiles, and environment profiles.
- Jointly generates tasks and success specifications grounded in the initial state.
- Uses an adaptive user simulator and an interchangeable agent backbone to produce multi-turn interactions.
- Combines rule-based checks, model-based assessment, and policy- and observation-derived invariants.

## Technical Approach

1. Select capabilities, a user profile, and an environment profile.
2. Generate a task and a success specification that are consistent with the initial environment state.
3. Run an adaptive user simulator against an assistant acting in the executable environment.
4. Check the trajectory using general rules, model-based assessment, and invariants derived from policies and observations.
5. Retain only trajectories that pass the quality-control stage for supervised fine-tuning.

## Results

- Across four environment sources, the pipeline retained **over 8,000 trajectories** containing **over 90,000 trainable assistant turns** after quality control.
- Supervised fine-tuning improved the average score across four representative benchmarks for both **Qwen3-4B** and **Qwen3-8B**.
- The resulting datasets were competitive with existing datasets; the abstract states that the code is publicly available.

## Relevance to Our Domain

TraceCraft is relevant to agent training because it addresses the data-generation bottleneck directly. The key design pattern is to ground tasks and success criteria in executable state, then verify intermediate behavior instead of relying only on final task completion.

## References

- Paper: https://arxiv.org/abs/2612.40269
- PDF: https://arxiv.org/pdf/2612.40269
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.40269
