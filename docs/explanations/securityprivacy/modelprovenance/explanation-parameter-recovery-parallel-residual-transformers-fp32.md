---
title: 'Parameter Recovery of Parallel-Residual Transformers under Finite Precision:
  Attack on Pythia-14M'
diataxis: Explanation
domain: security-privacy
topic: model-provenance
source: 'arXiv: Parameter Recovery of Parallel-Residual Transformers under Finite
  Precision: (arXiv:2612.13092)'
source_url: https://arxiv.org/abs/2612.13092
date: 2026-12-09
keywords:
- knowledge-base
- model-provenance
- security-privacy
- explanations
---
# Parameter Recovery of Parallel-Residual Transformers under Finite Precision: Attack on Pythia-14M

## Overview
Shen, Chen, Wang et al. (arXiv 2612.13092) demonstrate the **first complete black-box parameter recovery of a real pretrained Transformer backbone in native 32-bit (FP32) inference precision**, targeting the parallel-residual GPT-NeoX / Pythia family. Prior extraction attacks required 64–128-bit arithmetic on the target or only worked on simplified, randomly initialized models; this work breaks the FP32 barrier on an unmodified pretrained model (EleutherAI/pythia-14m) with zero ground-truth leakage.

## Problem Statement
Black-box model extraction was thought to be practically blocked at production-like precision: dropping the target to standard FP32 inference introduces severe rounding noise, deep-stack ill-conditioning, and trained-weight pathologies that defeat earlier probing methods. Published multilayer residual-decoupling attacks had never been evaluated on real pretrained weights at this precision.

## Key Contribution
- Full 6-layer backbone recovery of unmodified pythia-14m via a low-order algebraic + multi-scale refinement framework; synthetic 32-bit extraction scales up to 24 layers.
- **Recoverability limits below 32-bit**: proofs that sub-32-bit failures come strictly from *online* target rounding/overflow, not offline solver precision — the bottleneck is the target's arithmetic, not the attacker's math.
- **Slow-RoPE near-symmetry theorem**: ultra-slow rotary embeddings induce a finite-context near-symmetry in which elementary parameter deviations cancel during normal inference (i.e., some parameter changes are invisible to black-box probing).
- **Extraction tax finding**: comparing real Pythia-14M against matched random models, larger trained weight norms *help* extraction rise above rounding noise, but learned weight structure imposes a substantial additional cost.

## Technical Approach
The attack exploits the algebraic structure of parallel-residual (GPT-NeoX style) blocks, where attention and MLP outputs sum directly to the residual stream, enabling low-order algebraic identification of layer parameters from probes. Multi-scale refinement then repairs estimates corrupted by FP32 rounding. All analysis assumes the attacker sees only inputs/outputs of the served model — no weight access, no ground-truth leakage.

## Results
- Complete recovery of the real pythia-14m 6-layer backbone at native FP32.
- Synthetic extraction demonstrated up to 24 layers at 32-bit.
- Formal characterizations of when precision (target-side) makes recovery information-theoretically impossible, and a new RoPE-based defense-relevant phenomenon.

## Relevance to Our Domain
Model provenance and IP protection hinge on what a black-box adversary can reconstruct from a serving endpoint. This paper shows that commercial-grade FP32 inference is **not** a meaningful defense for parallel-residual architectures, and it gives model vendors two concrete levers: target-side precision below FP32 (which provably degrades the attacker's signal at the source) and RoPE configurations that create near-symmetries. Any serving stack exposing LLM APIs should treat weight secrecy as fragile.

## References
- Paper: https://arxiv.org/abs/2612.13092
- Related: [[explanation-full-parameter-extraction-gpt2]], [[explanation-are-ai-watermarks-valid]] (what black-box access actually leaks)
