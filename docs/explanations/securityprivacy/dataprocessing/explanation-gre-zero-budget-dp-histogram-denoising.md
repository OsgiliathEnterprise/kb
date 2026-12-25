---
title: GRE — Zero-Budget Histogram Denoising for DP Synthetic Text Generation
diataxis: Explanation
domain: security-privacy
topic: data-processing
source: arXiv (2612.29134)
source_url: https://arxiv.org/abs/2612.29134
date: 2026-12-19
keywords:
- knowledge-base
- data-processing
- security-privacy
- explanations
---
# Zero-Budget Denoising for Optimizing Differentially Private Synthetic Data Generation

## Overview
Private Evolution (PE) is the reference API-only framework for differentially private synthetic text: each iteration pays privacy budget to obtain a noisy nearest-neighbor vote histogram used to select synthetic candidates. This paper observes the histogram is *under-exploited* — it can be denoised for free, since any post-processing of already-noisy output consumes no additional privacy budget ("zero-budget"). The proposed denoiser, **GRE**, is a single convex program fusing two complementary priors.

## Problem Statement
In PE loops, the noisy vote histogram is used raw. The Laplace noise distorts candidate selection, degrading end-to-end synthetic-data quality (MAUVE) at tight privacy budgets (ε small). Spending more budget on better histograms is not an option — budget is the scarce resource.

## Key Contribution
- Proves the denoiser is legitimate **DP post-processing** of (noisy histogram + synthetic candidate graph + public vote-sum constraints) — no extra ε.
- **GRE estimator**: one convex program combining (a) a sum-to-N simplex constraint (preserves the known total, ignores geometry) with (b) Laplacian smoothness on the candidate kNN graph (uses geometry, ignores histogram constraints) — the two priors are complementary.
- **Degrees-of-freedom rule** for setting smoothing strength against *closed-loop* generation quality, motivated by the finding that histogram error, one-shot ranking accuracy and final PE quality are **not** monotonically connected.
- Honest reporting: GRE beats AugPE on MAUVE across all four ε on AG News but *lowers* it on DBpedia — the benefit is dataset-dependent.

## Technical Approach
min over histograms: data-fidelity to the noisy histogram + λ·xᵀLx (Laplacian of the candidate kNN graph), subject to x ≥ 0, Σx = N. λ chosen by a DOF heuristic targeting closed-loop MAUVE rather than proxy metrics.

## Results
- AG News: MAUVE improvement over AugPE at all four evaluated privacy budgets under top-N selection.
- DBpedia: degradation — a documented negative result that tempers the claim.

## Relevance to Our Domain
Practical DP data-release engineering: "squeeze existing noise before spending new budget" is a general privacy-accounting discipline for any pipeline emitting noisy aggregates (telemetry, analytics joins — cf. our privacy-preserving stream joins note). The three-metric dissociation is also a caution for evaluating any DP synthetic-data product.

## References
- Paper: https://arxiv.org/abs/2612.29134
- Related KB notes: explanation-privacypreserving-stream-joins-multiplicity-dp
