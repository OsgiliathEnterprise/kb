---
title: Exploiting Learned Routing Patterns for Efficient Mixture-of-Experts Inference
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: Exploiting Learned Routing Patterns for Efficient Mixture-of-Experts
  Inference (arXiv:2612.06435)'
source_url: https://arxiv.org/abs/2612.06435
date: 2026-12-03
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# Exploiting Learned Routing Patterns for Efficient Mixture-of-Experts Inference

## Overview

Mixture-of-Experts (MoE) models are "sparse" only in the number of experts activated per token — their *learned routers* are heavily imbalanced across tokens, sending far more traffic to some experts than others. This paper introduces **ExpertScaler**, a simple runtime policy that watches per-layer expert load and replicates persistently hot experts on nearby GPUs, removing straggler stalls and interconnect traffic **without touching the model or its routing decisions**.

## Problem Statement

Under expert parallelism, two problems follow directly from router skew:

1. GPUs hosting popular experts become **stragglers** — every layer waits for the busiest expert host.
2. Tokens routed to remote experts must **cross the interconnect**, adding latency and consuming bandwidth.

Replicating hot experts fixes both, but costs memory, and *when* replication pays off was poorly understood. The paper studies exactly that regime question.

## Technical Approach

ExpertScaler is a serving-runtime policy, not a model change:

- Track per-layer expert load with an **exponentially weighted moving average (EWMA)**.
- Within a memory budget, **replicate persistently hot experts** to additional GPUs.
- **Dispatch tokens to local replicas** when available — routing decisions and weights stay untouched.

Experiments cover two regimes, with routing obtained by applying each layer's router to token embeddings:

| Regime | Model | Result |
|---|---|---|
| Single NVSwitch node | Mixtral-8x7B (mild skew) | Full policy removes at most **4.9 %** of cross-GPU dispatches |
| Two 8×H100 nodes | DeepSeek-V3 (strong skew) | Replicas (chosen from profiling batches, then fixed) remove **48–72 %** of cross-node transfers on real text |

## Results

- Speedup on a stack of 10 routed-expert layers: up to **1.16× over GPUDirect-TCPXO** and **1.89× over TCP**.
- Replica memory cost: **≈10–11 GB per GPU**, repaying the copy cost within **85–187 batches**.
- Key regime insight: replication pays when skew is strong *and* the interconnect is the bottleneck (cross-node); within one NVSwitch node with a mildly skewed router, there is almost nothing to gain.

## Relevance to Our Domain

LLM serving on multi-node GPU clusters is a core KB topic. This gives a concrete, deployable policy (EWMA load tracking + budgeted hot-expert replication) and — equally valuable — the boundary conditions for when such replication is worth the memory, with measured transfer-reduction and payback numbers.

## References

- Paper: https://arxiv.org/abs/2612.06435
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.06435?fields=title,citationCount,year
