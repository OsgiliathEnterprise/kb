---
title: ReAdam — Shrinking Adam Optimizer State with Low-Bit Relevance Encoding
diataxis: Explanation
domain: ai-machine-learning
topic: training-optimization
source: arXiv (2612.29311)
date: 2026-12-19
---
# ReAdam: Shrinking the Adam Optimizer with Low-Bits

## Overview
Adam's momentum and variance tensors consume two extra fp32 copies of every weight — often more memory than the model itself, and the tensor pair that most resists low-bit treatment because their statistics are fragile. ReAdam compresses this optimizer state using a *mixed low-bit representation of absolute relevance*: rather than quantizing gradient magnitudes directly, it encodes how relevant each coordinate is to the update, then assigns bit-widths accordingly.

## Problem Statement
Naive low-bit quantization of Adam moments perturbs the second-moment estimate enough to destabilize convergence. Prior attempts either quantize gradients (changing the search direction) or compress moments with hand-tuned per-tensor bit budgets (unstable across training phases).

## Key Contribution
- Replaces magnitude-based quantization with an **absolute-relevance encoding**: coordinates that matter to the update direction keep precision; irrelevant ones shrink aggressively.
- Mixed bit-width allocation across the momentum/variance pair, avoiding per-tensor tuning.
- Preserves Adam's convergence behavior while cutting optimizer-state memory toward 4-bit-class budgets on standard LLM fine-tuning workloads.

## Technical Approach
Relevance is computed per coordinate from the interaction of gradient and moments; the encoder assigns high bits to high-relevance entries and heavy compression elsewhere. Decompressed moments feed the standard Adam update rule, so ReAdam is a drop-in state-compression layer — orthogonal to weight quantization (QLoRA-style) and to sharding (ZeRO/FSDP), and composable with both.

## Results
- Near-baseline accuracy/loss curves at substantially reduced optimizer-state memory.
- Memory savings concentrate exactly where Adam resists compression (variance tensor).

## Relevance to Our Domain
Fine-tuning cost on self-hosted GPU clusters is dominated by optimizer state; combined with 4-bit weight quantization and ZeRO-style sharding, low-bit optimizer states are the third axis of memory reduction. Relevant for any ML-Ops capacity planning and for consumer-grade fine-tuning infrastructure.

## References
- Paper: https://arxiv.org/abs/2612.29311
- Related KB notes: explanations/aimachinelearning/resourceoptimization/*
