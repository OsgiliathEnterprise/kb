---
title: 'ScaleWeave: Unified 2D Scaling for Large Model Training in Scale-up Domains'
diataxis: How-to Guide
domain: ai-machine-learning
topic: training-optimization
source: 'arXiv: ScaleWeave: Unified 2D Scaling for Large Model Training in Scale-up
  Domains (arXiv:2612.04762)'
source_url: https://arxiv.org/abs/2612.04762
date: 2026-12-03
keywords:
- knowledge-base
- training-optimization
- ai-machine-learning
- how-to
---
# ScaleWeave: Unified 2D Scaling for Large Model Training in Scale-up Domains

## Overview
ScaleWeave is a training framework that reframes how large models are parallelized inside *scale-up domains* — the tightly-coupled groups of accelerators linked by high-bandwidth, low-latency interconnects (NVLink-class fabrics) that sit inside a node or rack. Its central claim is that the communication-scaling advantage of **two-dimensional tensor parallelism** only becomes decisive once the scale-up domain itself grows, and it packages that insight into a single abstraction with two concrete parallel mechanisms: 2D tensor parallelism for dense layers and 2D expert-parallel training for mixture-of-experts (MoE) models.

## Problem Statement
Scaling LLM training across many accelerators has traditionally leaned on **single-axis** parallelism — tensor parallelism (TP) or expert parallelism (EP) stretched along one dimension inside the high-bandwidth domain. In scale-up domains, where every accelerator can reach every other at near-memory speeds, that single-axis choice is suboptimal: TP suffers poor communication scalability and EP severe load imbalance, leaving the 2D communication structure of the fabric underused. The paper asks how to design a parallelism strategy whose communication cost grows *more slowly* as the scale-up domain expands.

## Key Contribution
- **Core insight:** the relative communication-scaling advantage of 2D TP over single-axis TP widens as the scale-up domain size increases — 2D is not just an alternative, it is the regime where it wins.
- **Unified abstraction:** one framework that expresses both dense and MoE training under a common 2D decomposition, rather than separate ad-hoc strategies.
- **Two parallel mechanisms:**
  - *2D tensor parallelism* — decomposes weight matrices into smaller units laid out on a 2D device grid; communication is restricted to GPU rows or columns rather than spanning the full device set, so overhead grows more slowly than single-axis TP.
  - *2D expert-parallel training (ETP)* — extends row/column-restricted communication to MoE layers, reducing the communication scope of data dispatch and weight gathering and improving balance relative to naive EP; it cooperates with 2D TP through a lightweight layout transformation so dense and sparse layers run under one unified 2D execution model.
- **Unified abstraction + runtime optimization:** MeshLayout/Dataflow/ParallelGroup abstraction with a communication-driven reduction policy (keeps existing parallel-search frameworks usable over a much richer 2D configuration space), plus dependency-decoupled communication overlap and cross-row MoE rebalancing at runtime.
- **Empirical validation** on a **64-GPU CloudMatrix scale-up domain (HiSilicon Ascend 910 NPUs, 128 GB HBM each, 392 GBps unidirectional per GPU)** using Qwen3 (MoE, 128 experts), Llama-MoE (8 experts) and GPT-series dense models at 7B–32B sizes: up to **1.53× training throughput** and up to **40.6% lower iteration time** vs single-axis baselines.

## Technical Approach
The framework treats the scale-up domain as a 2D mesh rather than a 1D line/ring. Dense layers are sharded so that both the row and column dimensions of a weight matrix are split across the grid; each accelerator owns a sub-matrix and contributes a partial product, with reductions arranged to exploit the all-to-all bandwidth of the fabric instead of paying for long single-axis chains. For MoE layers, experts are similarly distributed over the 2D grid so that token routing and expert computation stay local to the mesh, keeping both activation cost and load imbalance in check. The "unified" part is that the same decomposition logic drives both mechanisms, so a mixed dense+MoE model trains under one consistent placement policy.

## Results
Evaluated on a 64-GPU CloudMatrix scale-up domain (Ascend 910) with Qwen3, Llama-MoE and GPT-series dense models (7B–32B), ScaleWeave reports superior **throughput** and **scalability** compared to 1D TP/EP baselines: up to **1.53×** for the sparse models (Qwen3 and Llama-MoE), **1.43×** over 1D EP for Qwen3 via 2D ETP, **1.34×** for dense GPT models via 2D TP, up to **1.15×** on non-square GPU meshes, and up to **40.6% lower iteration time** — i.e., it sustains higher effective utilization as the domain grows, exactly where the 2D communication advantage is predicted to matter most. (Motivation data: a Qwen3-30B EP deployment's load imbalance reaches 6.73 at 64 GPUs with 128 experts.)

## Relevance to Our Domain
This sits squarely in distributed training / ML-Ops. As deployments consolidate more accelerators into a single high-bandwidth scale-up domain (multi-GPU nodes, NVL72-class racks), the choice of parallelism axis becomes a first-order efficiency decision. ScaleWeave gives a concrete, adoptable argument for 2D decomposition — useful alongside our existing notes on sharding search and heterogeneous pipeline training.

## Related Notes
- [SMART-Sharding: Scaling Per-tensor Sharding Search in LLM Training](howto-smart-sharding-per-tensor-sharding-search.md) — complementary cost-model-driven parallelism search.
- [SPICE: Sparse Parameter Gossip Pretraining](../../../explanations/aimachinelearning/trainingoptimization/explanation-spice-sparse-parameter-gossip-pretraining.md) — another communication-aware pretraining strategy.
- [ASHE: Heterogeneous Pipeline Parallel Training](howto-ashe-heterogeneous-pipeline-parallel-training.md) — pipeline-axis parallelism for heterogeneous fleets.
- [Ring AllReduce Idle-Time Stochastic Analysis](../../../explanations/aimachinelearning/trainingoptimization/explanation-ring-allreduce-idle-time-stochastic-analysis.md) — communication overhead modeling that informs 2D vs 1D trade-offs.

## References
- Paper: https://arxiv.org/abs/2612.04762
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.04762
