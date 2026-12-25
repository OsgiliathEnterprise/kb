---
title: Differentially Private Hierarchical Counts — Top-Down Consistent Release
diataxis: Explanation
domain: security-privacy
topic: data-processing
source: arXiv (2612.28307)
source_url: https://arxiv.org/abs/2612.28307
date: 2026-12-20
keywords:
- knowledge-base
- data-processing
- security-privacy
- explanations
---
# Improved Consistent Release of Hierarchical Counts (Top-Down DP Mechanism)

## Overview
Publishing subtree counts of a leaf-labelled hierarchy (think: census tables over geography trees) under differential privacy faces a consistency constraint: every parent estimate must equal the sum of its children. The dominant prior approach adds independent noise to all subtree counts and then *post-processes* onto consistent estimates — accuracy improves, privacy is unchanged. Lebeda, Pagh & Sejer show the better design is the one the US Census Bureau already uses in spirit: **release top-down, estimating children from fresh noise conditioned on the released parent** — and they make it provably better than noise-then-project.

## Problem Statement
Given points at the leaves of a rooted tree, release differentially private subtree counts minimizing the **maximum variance** of unbiased, consistent estimates. Existing mechanisms either pay extra variance for consistency (post-processing) or lack guarantees for arbitrary tree shapes.

## Key Contribution
- **Top-down consistent mechanism**: children estimated from fresh noisy counts subject to the released parent estimate (Census TopDown-style), matching or beating post-processing approaches.
- **Closed-form privacy calibration**: calibrating noise so every estimate has variance V yields unbiased consistent estimates in **linear time** satisfying ρ-zCDP with ρ = (1/2V)·(1 + max over root-to-leaf paths P of Σ (d_ℓ−1)/(d_ℓ+1)), where d_ℓ are node degrees along the path — valid for hierarchies of arbitrary shape.
- **Up to 45% lower maximum variance** than i.i.d. Gaussian noise + consistency post-processing for deep binary trees.
- **Matching lower bound**: for complete trees, no factorization mechanism with Gaussian noise achieves smaller maximum variance — the mechanism is optimal in that class.
- **Practical extras**: adaptive hierarchy extension (expand a leaf without re-releasing the past), top-down rounding to **consistent unbiased integers** at &lt;1/6 extra variance, and extension to linear-query workloads per subtree (optimal among Gaussian factorization mechanisms for complete trees).
- Builds on the nominal wavelet transform of Privelet (TKDE 2011) and generalizes Cascade Sampling (AISTATS 2025).

## Technical Approach
The mechanism flows down the tree: release the root count with calibrated noise, then each child is drawn from fresh noise conditioned to sum to its parent. Calibrating per-estimate variance (rather than per-level budget) is what unlocks the tight zCDP bound on irregular trees; the wavelet/cascade view explains why no post-processing gain remains.

## Relevance to Our Domain
Statistical-release pipelines (aggregated telemetry, usage analytics, census-style publications) increasingly need privacy guarantees with *usable, internally consistent* tables — inconsistent parent/child counts destroy downstream trust. This gives an implementable, optimal-in-class recipe: linear-time top-down release, integer rounding, and adaptive extension, with an explicit privacy-variance trade-off formula. Companions in this KB topic: Private Evolution zero-budget denoising (arXiv:2612.29134) and privacy-preserving stream joins (arXiv:2612.29270).

## References
- Paper: https://arxiv.org/abs/2612.28307
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.28307
- Related: Census TopDown Algorithm (US Census Bureau); Privelet (Xiao, Wang, Gehrke, TKDE 2011); Cascade Sampling (AISTATS 2025)
