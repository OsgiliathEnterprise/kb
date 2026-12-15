---
title: Beyond the Reward Curve — Profiling and Predicting the Systems Cost of RL Post-Training
diataxis: Explanation
domain: ai-machine-learning
topic: ml-ops
source: arXiv
source_url: https://arxiv.org/abs/2612.19411
date: '2026-12-15'
keywords:
- knowledge-base
- ml-ops
- ai-machine-learning
- explanations
---
# Beyond the Reward Curve — Profiling and Predicting the Systems Cost of RL Post-Training

## Overview
Everyone watches reward curves when running RL post-training (RLHF-style fine-tuning with PPO, GRPO, DAPO), but the curve tells you nothing about what the run is *costing* in wall-clock, tokens, or GPU time. This paper treats RL post-training as a distributed systems workload and measures its true systems cost across a large design space: 243 Qwen3 runs (0.6B, 1.7B, 4B parameters) crossing three algorithms (PPO, GRPO, DAPO) with three rollout schedules (synchronous, tail batching, SortedRL-style on-policy). The headline lesson: **algorithm choice dominates systems cost far more than model size**, and intuitive utilization metrics (like request idle) can be actively misleading.

## Problem Statement
The cost of an RL post-training update depends on the algorithm, the rollout scheduling policy, and the amount of token work the evolving policy generates (which changes during training). Teams budget RL runs using heuristics borrowed from SFT — parameter count, GPU utilization — and get surprised. There was no systematic measurement separating these factors or a predictive cost model.

## Key Contribution
- A 243-run empirical study of RL post-training systems cost, separately tracking *attempted* vs *accepted* tokens, phase times, request idle, memory, and accuracy.
- Evidence that **algorithm dominates**: synchronous PPO takes 237 s/update vs 168 s for GRPO at 0.6B (414 vs 266 at 4B); synchronous DAPO throws away 58–62% of generated response tokens.
- A counterintuitive finding on scheduling: SortedRL reduces GRPO request idle from 51.2% to 30.7% yet *increases* update time to 203 s — lower idle can mean slower training.
- Sub-linear scaling in this regime: a 2.89× larger model (0.6B→1.7B) costs only a median 1.23× per update.
- A phase-decomposed cost model using architecture-derived work estimates: 3.45% MAPE on unseen 0.6B workloads; when fitted at 0.6B+1.7B and frozen, it forecasts 4B cost at 12.0% MAPE overall (2.2% at default workload) — but naive one-size transfer overestimates by 1.9–3.3× because time-per-FLOP does not transfer across sizes.

## Technical Approach
The authors run a full factorial sweep (algorithm × schedule × size × workload) with multiple seeds, instrumenting each update into phases. The cost model splits each update into its phases and predicts phase cost from work quantities derivable from the model architecture (token volumes, FLOPs), then validates cross-workload and cross-size forecasting by fitting on small sizes and predicting the largest.

## Results
- PPO ≈ 1.4–1.55× slower per update than GRPO; DAPO wastes over half its generated tokens under synchronous scheduling.
- Request idle and GPU utilization are poor budgeting proxies; the paper recommends budgeting **attempted token work** instead.
- Cost prediction works well within a regime once the model is fitted on at least two sizes.

## Relevance to Our Domain
For anyone operating LLM training/serving infrastructure, this is a field guide to RL post-training capacity planning: pick GRPO over PPO when quality allows, distrust idle-based utilization dashboards, and size RL clusters by attempted token throughput rather than FLOPs. It complements our token-budget and serving-throughput notes and the test-time policy optimization explanation.

## References
- Paper: https://arxiv.org/abs/2612.19411 (arXiv:2612.19411, cs.AI/cs.DC/cs.LG, submitted 2026-12-11)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.19411
