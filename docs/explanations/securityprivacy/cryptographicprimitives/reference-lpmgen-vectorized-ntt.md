---
title: 'LPMGen: Generating Vectorized NTT-Based Polynomial Multipliers for Lattice
  Cryptography'
diataxis: Explanation
domain: security-privacy
topic: cryptographic-primitives
source: 'arXiv: LPMGen: Generating Vectorized NTT-Based Polynomial Multipliers for
  Lattice Cryptography (arXiv:2612.41018)'
source_url: https://arxiv.org/abs/2612.41018
date: 2026-12-27
keywords:
- knowledge-base
- cryptographic-primitives
- security-privacy
- explanations
---
# LPMGen: Generating Vectorized NTT-Based Polynomial Multipliers for Lattice Cryptography

## Overview
LPMGen automatically generates vectorized number-theoretic-transform polynomial multipliers for lattice-based cryptography. It targets AVX2 and AVX-512 with C and Jasmin backends, combining schedule selection, coefficient-layout optimization, modular-reduction optimization, and target-specific autotuning.

## Technical Reference
- **Scope**: forward NTT, multiplication in the NTT domain, and inverse NTT.
- **Targets**: AVX2 and AVX-512 vector architectures.
- **Backends**: C and Jasmin.
- **Optimization**: joint coefficient layouts and modular reductions across the complete product.
- **Schedule selection**: a cost model shortlists schedules and an autotuner chooses compiled kernels on the target processor.
- **Evaluation setting**: complete AVX2 products for 23 dimension–modulus pairs on an Intel Xeon Platinum 8380.

## Reported Cycle-Count Comparisons
- Generated C versus `pq-crystals` assembly on AVX2: **6.9% fewer cycles for ML-KEM** and **5.6% fewer for ML-DSA**.
- Jasmin on AVX2: **9.5% fewer cycles than libjade for ML-KEM** and **20.4% fewer than formosa-mldsa for ML-DSA**.
- Under Anthropic FastPQ interfaces: forward transforms reduced cycles by **10.1–19.1%** on AVX2.
- Against three NGCC submissions with matched product interfaces and AVX2 forward/inverse NTTs: **17.1–42.0% fewer cycles**.
- KpqC HAETAE-2: **1.5% fewer cycles per product** than a SUPERCOP AVX2-kernel baseline.
- Saber on AVX2 with Clang: **27.7% fewer cycles than Toom–Cook** and **7.1% fewer than multi-modulus NTT**.
- Saber with GCC: within **1% of Toom–Cook**, but **8.2% more cycles than multi-modulus NTT**.

## Relevance to Our Domain
LPMGen is a reference for reproducible cryptographic implementation performance. It shows why polynomial-ring choice, coefficient layout, reduction strategy, backend, compiler, and target CPU must be evaluated together. The compiler-dependent Saber results are a useful reminder not to generalize one backend's ranking to every toolchain.

## References
- Paper: https://arxiv.org/abs/2612.41018
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.41018 (citationCount=0 at check time)
