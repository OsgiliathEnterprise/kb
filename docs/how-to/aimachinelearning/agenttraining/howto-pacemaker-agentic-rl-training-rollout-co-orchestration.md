---
title: 'Pacemaker: Keeping Training Fed in Long-Horizon Agentic RL via Progress-Driven
  Training-Rollout Co-Orchestration'
diataxis: How-to Guide
domain: ai-machine-learning
topic: agent-training
source: 'arXiv: Pacemaker: Keeping Training Fed in Long-Horizon Agentic RL via Progress-Driven
  (arXiv:2611.37166)'
source_url: https://arxiv.org/abs/2611.37166
date: 2026-11-30
keywords:
- knowledge-base
- agent-training
- ai-machine-learning
- how-to
---
# Pacemaker: Keeping Training Fed in Long-Horizon Agentic RL via Progress-Driven Training-Rollout Co-Orchestration

## Overview

Pacemaker is a co-orchestration framework for long-horizon agentic RL — the regime where an LLM is trained over multi-turn inference *and* tool execution, and each rollout takes from seconds to minutes. It treats **complete-group delivery rate (Groups/s)** as the single control objective and closes the loop across admission, scheduling, and resource allocation around it. On a 124B hybrid linear-attention MoE model across 64 H200 GPUs it delivers 1.30–1.84× end-to-end throughput over QwenGyre, AReaL, and veRL without convergence degradation.

**Authors/venue**: Songyun Qu, Yongzhi Xu, Tao Wu, Yijie Chen, Xiaowei Zhu, Zhenxuan Pan. arXiv:2611.37166, 27 Nov 2026, cs.DC.

## Problem Statement

Under group-relative algorithms such as GRPO, long-horizon agentic rollouts create a **two-level long tail**:

1. **Within a group**: wide variance in interaction depth and tool latency means one straggler rollout stalls the *entire* sampling group (groups are consumed only when complete).
2. **Across groups**: staggered group completions intermittently starve the trainer between deliveries.

Existing RL systems address this with cross-step trajectory backfilling or by shifting GPUs from inference to training. Both leak GPU time into low-batch tail decoding, state recomputation, and barrier stalls, because they ignore the **temporal alignment** between when complete groups are supplied and when training consumes them — i.e., they do not conserve *effective multi-step progress*.

## How Pacemaker Works (the three layers)

**L1 — Water-level-gated dynamic admission.** Backfill freed rollout slots without KV-cache thrashing (admission is gated on a "water level" of cache occupancy), and selectively migrate nearly-complete groups when rollout GPUs are reclaimed for training, so in-flight work is not discarded.

**L2 — Group-priority spatio-temporal scheduling.** Combines group-barrier-aware prioritization (rollouts close to completing their group get priority), coordinated KV/Mamba state protection (state of barrier-critical rollouts is protected from eviction/recomputation), and adaptive prefill batching.

**L3 — Coverage-driven training-rollout resource allocation.** Triggers an initial segmented training phase whenever its execution *hides* the remaining tail rollout — i.e., training starts on already-complete groups exactly when it overlaps the long-tail rollouts still running, instead of waiting at a barrier or stealing GPUs mid-rollout.

## Results

- **Workload**: 124B-parameter hybrid linear-attention (KDA/Mamba) MoE LLM, 64 H200 GPUs.
- **Throughput**: 1.30×–1.84× end-to-end speedup over QwenGyre, AReaL, and veRL.
- **Quality**: no convergence degradation relative to the baselines.

## Relevance to Our Domain

If you run GRPO-style agentic RL (tool-using, multi-turn rollouts), this is a concrete recipe for eliminating the two classic GPU-waste sources — barrier stalls on stragglers and idle training between group completions. The design principle worth stealing even without adopting Pacemaker wholesale: **optimize for complete-group delivery rate as the control metric**, not raw rollout throughput or trainer utilization in isolation. It also complements our notes on [TAILROLL](../../../explanations/aimachinelearning/trainingoptimization/explanation-tailroll-tail-aware-rollout-acceleration.md) (tail-aware rollout acceleration) and batch makespan reduction for agent workloads — Pacemaker attacks the same long tail from the orchestration layer rather than the inference engine.

## References

- Paper: https://arxiv.org/abs/2611.37166
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.37166
