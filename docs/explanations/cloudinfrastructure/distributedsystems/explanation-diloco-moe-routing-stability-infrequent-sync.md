---
title: 'Distributed MoE Pretraining with DiLoCo: Routing Stability Under Infrequent
  Synchronization — Why MoE Layers Must Sync in Lockstep'
diataxis: Explanation
domain: cloud-infrastructure
topic: distributed-systems
source: 'arXiv: Distributed MoE Pretraining with DiLoCo: Routing Stability Under Infrequent
  (arXiv:2612.01273)'
source_url: https://arxiv.org/abs/2612.01273
date: 2026-12-02
keywords:
- knowledge-base
- distributed-systems
- cloud-infrastructure
- explanations
---
# Distributed MoE Pretraining with DiLoCo: Routing Stability Under Infrequent Synchronization — Why MoE Layers Must Sync in Lockstep

## Overview

This paper studies whether Mixture-of-Experts (MoE) models can be pretrained with DiLoCo-style low-communication data parallelism — where each worker trains independently for many steps and the workers only periodically average what they learned. The short answer: yes, and the extra cost is small, *provided* the MoE layers are synchronized in lockstep with the shared layers. A 35-run controlled study pinpoints exactly which synchronization choices matter and which do not.

## Problem Statement

Training large models across many machines is often limited by inter-machine bandwidth. Low-communication schemes like DiLoCo reduce traffic by letting workers drift for long stretches before averaging — but MoE models looked like a risky fit: each token visits only a few experts, so independent workers might drift apart in *which* experts they use, and naive averaging could upset load balance or expert specialization. No prior work quantified how much (or whether) MoE breaks under infrequent synchronization.

## Key Contribution

- A controlled pretraining study of a small MoE language model (78M parameters, 17M active per token) on FineWeb-Edu: DiLoCo-style data parallelism across 2 or 4 workers, sync intervals from 16 to 256 steps, two load-balancing methods, and several ways of splitting synchronization across router, MoE layers, and shared layers — benchmarked against a dense model of the same active size (35 runs total).
- Four findings:
  1. **The MoE tax is small and flat.** The extra validation-loss cost an MoE pays under DiLoCo beyond an equivalent dense model is 0.02–0.03, does not grow with the sync interval, and holds across seeds, balancing methods, and outer learning rates.
  2. **Routers stay aligned on their own.** Late in training, independent workers route to the same experts 94–97% of the time; averaging preserves load balance and expert specialization without intervention.
  3. **The real danger is asymmetric sync frequency.** Letting MoE layers sync *less often* than shared layers — even though experts hold about 72% of the parameters — raises validation loss by up to 0.95 versus syncing everything together, and performs worse than simply syncing everything less often while sending more data per sync.
  4. **Router-targeted fixes do nothing measurable.** Syncing the router more often, weighting experts by token counts, or changing how balancing biases are merged produces no detectable improvement.

## Technical Approach

The authors treat synchronization *placement* as a design variable: instead of one global averaging step, different component groups (router / MoE expert layers / shared layers) can be synced on different schedules. The study measures validation loss under each placement to isolate which drift is actually harmful. The mechanism behind finding 3 is that expert weights and the dense layers they plug into must stay mutually consistent — stale experts paired with fresh shared layers corrupt the composition, and no router-side correction compensates for it.

## Results

- Practical rule distilled from the data: **keep MoE layers in lockstep with shared layers, and save bandwidth by making the (joint) sync less frequent** rather than by desynchronizing component groups.
- Code and data: https://github.com/ethxin0011/DiLoCoMoE_Parallelism

## Relevance to Our Domain

For teams running or planning low-communication distributed pretraining (geo-distributed training, bandwidth-constrained clusters), this is a directly actionable design constraint for MoE architectures: the synchronization schedule should be uniform across model components. It complements existing KB coverage on sharded data parallelism (SS-HSDP) and sparse gossip pretraining (SPICE) by covering the MoE-specific failure mode of component-wise sync skew.

## References

- Paper: https://arxiv.org/abs/2612.01273
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.01273
- Authors: Esther Xin (published 2026-12-01; 14 pages, 5 figures, 7 tables)
