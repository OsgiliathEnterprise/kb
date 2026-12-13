---
title: 'Certunda: Certified Rounding for Bit-Identical LLM Inference Across Independent
  Implementations'
diataxis: Explanation
domain: ai-machine-learning
topic: ml-reproducibility
source: 'arXiv: Certunda: Certified Rounding for Bit-Identical LLM Inference Across
  Independent (arXiv:2612.12468)'
source_url: https://arxiv.org/abs/2612.12468
date: 2026-12-09
keywords:
- knowledge-base
- ml-reproducibility
- ai-machine-learning
- explanations
---
# Certunda: Certified Rounding for Bit-Identical LLM Inference Across Independent Implementations

## Overview

Components of an LLM system that *should* compute the same function don't: an RL training engine rescores rollouts with different log-probabilities than the inference engine that generated them, different GPU vendors produce different outputs, and auditors cannot separate tampering or bugs from numerical noise. Certunda attacks this from a different angle than deterministic kernels: instead of mandating *how* every component computes, it **specifies the result** — every stored value must be the exact result of its operation rounded once ("correctly rounded inference") — and then certifies, per output, that a fast tensor-core computation meets that standard.

**Authors**: Yunqi Zhang, Vassil Dimitrov, Shaileshh Bojja Venkatakrishnan, Shayan Hamidi Dehshali. arXiv:2612.12468, 8 Dec 2026, cs.LG/cs.CL/cs.DC/cs.MS.

## Problem Statement

Floating-point non-associativity means implementations that sum products in different orders produce last-bit differences, and BF16 rounding can flip the stored value. Existing fixes — deterministic, batch-invariant kernels — force every component to run the *same kernels in the same order*, tying agreement to a single implementation. That is unacceptable whenever the system legitimately spans engines (train vs. infer), vendors (NVIDIA vs. AMD), or parallelism layouts.

## Key Contribution

- **Result-specification instead of process-specification**: any two implementations compliant with correctly-rounded inference produce identical bits, regardless of kernels, batching, parallelism, or GPU vendor.
- **Certified rounding**: keeps fast tensor-core arithmetic; proves most outputs are correctly rounded using a rigorous error bound from a validated hardware model, and recomputes only the failures (only **2–8% of linear-layer outputs** need recomputation for Llama-3.1-8B).
- **Attention-specific technique**: an integer base-2 running maximum makes FlashAttention's BF16 probabilities independent of tiling.

## Technical Approach

Certunda is the paper's implementation of the certified-rounding contract. For each output, an error bound derived from a validated model of the hardware proves the tensor-core result already rounds correctly; when the proof fails, the value is recomputed exactly. For attention, replacing the floating-point running maximum with an integer base-2 maximum removes the tiling dependence that normally perturbs BF16 softmax probabilities.

## Results

- **Bit-identical whole-model outputs** for Llama-3.1-8B-Instruct on NVIDIA H100 and AMD MI300X across batch sizes, tensor-parallel degrees, and decoding modes.
- **RL consistency**: rollouts generated on MI300X and rescored on H100 agree on *every* log-probability; by contrast, vLLM and Hugging Face differ on more than 90% of tokens.
- **Overhead**: 1.6–2.2× the uncertified kernel in small-batch decoding; with FP64 matrix units for larger batches, 6–144× faster than exact accumulation.

## Relevance to Our Domain

This is the inference-side counterpart to CertiSum (training-side bitwise determinism, covered in this vault) and UniMatch (bitwise-consistent RL). Bit-identical cross-vendor inference unlocks three things we care about operationally: trustworthy RLHF/RL pipelines (no train/infer log-prob drift), heterogeneous GPU fleets (NVIDIA + AMD serving one model), and auditability (numerical noise is no longer an excuse that hides tampering or bugs).

## References
- Paper: https://arxiv.org/abs/2612.12468
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.12468
- Related in vault: [CertiSum](explanation-certisum-mxfp4-bitwise-training.md), [UniMatch](explanation-unimatch-bitwise-consistent-llm-rl.md)
