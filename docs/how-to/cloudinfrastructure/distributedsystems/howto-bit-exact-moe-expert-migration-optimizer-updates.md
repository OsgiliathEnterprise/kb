---
title: Preserving Optimizer Updates When Experts Move in MoE Training
diataxis: How-to Guide
domain: cloud-infrastructure
topic: distributed-systems
source: 'arXiv: Preserving Optimizer Updates When Experts Move in MoE Training (arXiv:2612.01222)'
source_url: https://arxiv.org/abs/2612.01222
date: 2026-12-04
keywords:
- knowledge-base
- distributed-systems
- cloud-infrastructure
- how-to
---
# Preserving Optimizer Updates When Experts Move in MoE Training

## Overview

Moving a mixture-of-experts (MoE) expert between GPUs during training can silently change the optimizer update even when gradients are identical. This paper by Lai, Qin, Hu, Wang, Lu and Yang demonstrates the failure concretely — in one Qwen3 update, regrouping squared gradients for clipping shifted the FP32 norm by a single unit in the last place (ulp) and changed the stored BF16 weights — and then gives a procedure that makes expert migration **bit-for-bit exact** while actually speeding up updates.

## Problem Statement

Expert placement changes are routine in MoE training: load rebalancing, failure recovery, live repacking. But floating-point reductions are order-sensitive, so changing which rank owns an expert changes the order of gradient accumulation, clipping norms, and optimizer state. The result is non-reproducible runs: two jobs with identical data and hyperparameters diverge the moment an expert moves. Teams either avoid moving experts (accepting imbalance) or accept silent divergence (losing reproducibility guarantees).

## How to Do It

1. **Preserve token order** across the migration — the sequence in which tokens contribute gradients must stay invariant regardless of which GPU owns the expert they touch.
2. **Preserve the timing of gradient writes relative to scaling** — when a gradient lands with respect to any scaling step must not change, or downstream reductions see different values.
3. **Compute FP32 partial sums on the new owners**, then have the **original ranks accumulate them in native order**. The arithmetic that used to happen on rank A still happens "at" rank A's accumulation point, even though the expert now lives elsewhere.
4. **Verify bit-for-bit**: probe every full-gradient step and every optimizer checkpoint through migration and back, comparing against a native (no-migration) Megatron run. With AdamW on the new owners, all four pretrained models in the study matched natively at every probe.
5. **Exploit the layout for speed**: once updates are placement-invariant, choose placements for performance. A prefitted Qwen3-30B-A3B-Base layout cut complete-update time by **3.84%** versus native NCCL at the original placement on 16 A100s; sending FP32 partial sums instead of full gradients in reusable buffers shortened updates a further **1.30%**.

## Results

- Bit-exact optimizer state through expert migration and return on four pretrained models (AdamW), verified at every full-gradient probe and optimizer checkpoint.
- 3.84% complete-update time reduction from a prefitted layout; +1.30% from partial-sum communication — with no reproducibility cost.

## Relevance to Our Domain

The KB's MoE coverage (EchoMoE, BRAID-MoE, SPICE, DiLoCo) focuses on serving efficiency and routing stability; this note adds the **reproducibility axis**: expert movement is a first-class operation in fault-tolerant and elastic MoE training, and bit-exactness under placement change is what makes checkpointing, failure recovery, and run-to-run comparison trustworthy. The verification recipe (full-gradient probes + optimizer checkpoints against a native baseline) is directly reusable for any team doing live expert rebalancing.

## References

- Paper: https://arxiv.org/abs/2612.01222
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.01222
- Related KB notes: `cloud-infrastructure/distributed-systems/` (HalfBit optimizer-state fault tolerance, Diloco MoE pretraining), `cloud-infrastructure/llm-serving/` EchoMoE
