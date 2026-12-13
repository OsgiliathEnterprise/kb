---
title: 'SMART-Sharding: Scaling Per-tensor Sharding Search in LLM Training with Symbolic
  Dynamic Programming'
diataxis: How-to Guide
domain: ai-machine-learning
topic: training-optimization
source: 'arXiv: SMART-Sharding: Scaling Per-tensor Sharding Search in LLM Training
  with Symbolic (arXiv:2612.02689)'
source_url: https://arxiv.org/abs/2612.02689
date: 2026-12-03
keywords:
- knowledge-base
- training-optimization
- ai-machine-learning
- how-to
---
# SMART-Sharding: Scaling Per-tensor Sharding Search in LLM Training with Symbolic Dynamic Programming

## Overview

Distributed training of frontier LLMs partitions weights and activations across thousands of chips, and the sharding decisions dictate communication costs and training efficiency under strict memory limits. Conventional frameworks bind network axes to **static parallelism roles** (FSDP, TP, EP) across a whole layer, which excludes potentially faster per-tensor partitioning strategies. SMART-Sharding is an automated framework that makes cluster-scale per-tensor sharding search tractable by compiling local roofline formulas into reusable symbolic cost tables and then running memory-aware dynamic programming over them.

## Problem Statement

- Conventional training stacks assign each network axis a fixed parallelism role (FSDP/TP/EP) per layer — a coarse choice that can leave speed on the table.
- Per-tensor sharding search is combinatorially explosive: at cluster scale the candidate space is far too large to enumerate.

## How-to: The SMART-Sharding Procedure

1. **Model local costs symbolically.** For each tensor, express its compute/communication cost as a roofline formula over the sharding variables (how it is split across which axes), rather than evaluating numbers per candidate plan.
2. **Compile reusable symbolic cost tables.** Build these cost tables **once** for the target cluster hardware/topology. They are reusable across search runs and topologies.
3. **Run memory-aware dynamic programming.** Search the per-tensor sharding space with DP that respects per-chip memory limits, finding the **minimum-time feasible plan without enumerating complete plans**.

## Results

On a modeled **32,768-chip TPU cluster**:

| Metric | Value |
|--------|-------|
| Cost-table build time (once) | 206 s |
| Search space per 3D-torus topology | 2.1 × 10³⁴ candidates |
| Median search time (on CPUs) | 92 s |
| Predicted per-layer speedup vs best conventional strategy (5 frontier MoE models) | 1.22–1.78× |

SMART-Sharding also identifies feasible plans on topologies where conventional static-role approaches fail to find one at all.

## Relevance to Our Domain

Relevant to ML training and distributed-systems coverage. The core transferable technique — **compile per-component cost models into symbolic tables once, then run memory-aware DP over the combinatorial space** — is a general recipe for making large configuration searches (sharding, partitioning, placement) tractable without brute-force enumeration. For teams tuning LLM training parallelism, it quantifies the headroom left on the table by static FSDP/TP/EP role assignment (1.2–1.8× per layer in their models).

## References

- Paper: https://arxiv.org/abs/2612.02689 (cs.DC — Noorbakhsh, Kushnir, Sreedhar, Subramanian, Alizadeh; 16 pages)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.02689
- Related: `explanation-llm-inference-parallelism-compute-communication-tradeoffs.md`, `howto-basp-batch-aware-sequence-parallelism-llm-training.md`
