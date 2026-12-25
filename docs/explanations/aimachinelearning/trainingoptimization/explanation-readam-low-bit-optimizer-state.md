---
title: ReAdam — Scale-Normalized Reformulation of Adam for Low-Bit Optimizer State
diataxis: Explanation
domain: ai-machine-learning
topic: training-optimization
source: arXiv (2612.29311)
source_url: https://arxiv.org/abs/2612.29311
date: 2026-12-20
keywords:
- knowledge-base
- training-optimization
- ai-machine-learning
- explanations
---
# ReAdam: Reformulating Adam for Low-bit Quantization

## Overview
Adam's momentum and variance tensors consume two extra fp32 copies of every weight — often more memory than the model itself. Existing memory-efficient optimizers keep Adam's *raw* moment representation and quantize the two moments independently, but raw moments are unbounded and outlier-prone, forcing elaborate, memory-hungry quantization schemes. ReAdam (Prabhu, Jurafsky & Jyothi, arXiv:2612.29311, Dec 2026) asks a different question: rather than improving *how* Adam's state is quantized, can the state itself be **reparameterized** to be inherently compression-friendly?

## Problem Statement
Naive low-bit quantization of Adam moments perturbs the second-moment estimate enough to destabilize convergence. Prior attempts either quantize gradients (changing the search direction) or compress the raw moments with increasingly sophisticated quantizers (unstable because the statistics are heavy-tailed and unbounded).

## Key Contribution
- **Scale-normalized reformulation**: the optimizer state is separated into (i) a *gradient scale* and (ii) a *normalized quantity* that corresponds directly to Adam's effective update — replacing the raw first/second moments as the objects to store.
- **Square root of the second moment** is established as a particularly effective choice for the scale coordinate.
- **Mathematically equivalent to Adam**: ReAdam is a reformulation, not an approximation — same update rule once the two new coordinates are decompressed.
- Both new coordinates are far more compression-friendly than Adam's raw moments.

## Technical Approach
Instead of storing momentum and variance, ReAdam stores (scale, normalized-update) pairs per coordinate and feeds the decompressed equivalents into the standard Adam update. Because the normalized quantity is bounded and well-scaled, standard low-bit quantizers work without per-tensor tuning. This makes ReAdam a drop-in state-reparameterization layer — orthogonal to weight quantization (QLoRA-style) and to sharding (ZeRO/FSDP), and composable with both.

## Results
- On par with existing low-bit optimizers across multiple benchmarks and **three modalities: text, speech, and vision**.
- **5.3% relative reduction in optimizer-state memory** vs. prior low-bit optimizers (modest but consistent, on top of the low-bit baseline).
- Implementation ships as a bitsandbytes fork.

## Relevance to Our Domain
Fine-tuning cost on self-hosted GPU clusters is dominated by optimizer state; combined with 4-bit weight quantization and ZeRO-style sharding, low-bit optimizer states are the third axis of memory reduction. Relevant for any ML-Ops capacity planning and for consumer-grade fine-tuning infrastructure.

## References
- Paper: https://arxiv.org/abs/2612.29311 (Darshan Prabhu, Dan Jurafsky, Preethi Jyothi; submitted 2026-12-17)
- Code: https://github.com/Darshan7575/bitsandbytes
- Verified against arXiv abstract, 2026-12-20 (KB Zookeeper enrichment)
- Related KB notes: explanations/aimachinelearning/resourceoptimization/*
