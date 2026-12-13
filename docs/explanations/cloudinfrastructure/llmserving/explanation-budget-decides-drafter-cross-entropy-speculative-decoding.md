---
title: 'The Budget Decides the Drafter: Cross-Entropy Rates for Speculative Decoding'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: The Budget Decides the Drafter: Cross-Entropy Rates for Speculative
  Decoding (arXiv:2612.04869)'
source_url: https://arxiv.org/abs/2612.04869
date: 2026-12-04
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# The Budget Decides the Drafter: Cross-Entropy Rates for Speculative Decoding

## Overview

Speculative decoding lets a small **drafter** propose tokens that a large **target** model verifies without changing the output distribution. Serving systems run drafters at very different budgets — from three-token chains to trees of hundreds of nodes — yet drafters are trained and compared with a *single* number. This paper shows that **the right metric depends on the budget**: it derives how many tokens a drafter's proposals get accepted as a function of draft-tree size and the drafter's cross-entropy on the target's text, proves the rate for dependent text, and shows the budget also selects the *protocol* (sampled chains vs. trees) and the drafter's optimal "sharpness."

## Problem Statement

Drafters are evaluated with one aggregate number regardless of how they will actually be deployed. But a drafter used as an 8-token sampled chain is a different operating point than one used as a 256-node tree — and the quantity that predicts acceptance differs between them. Comparing drafters at a single, budget-agnostic metric mis-ranks them for real serving budgets.

## Key Contribution

- **Total-variation vs. cross-entropy regimes.** A *single* draft token is accepted with a probability set by **total variation** between drafter and target. A *tree* of $B$ draft nodes holding the drafter's most likely prefixes accepts about $\log B / C_T(q)$ tokens, where $C_T(q)$ is the drafter's **cross-entropy** on the target's text — a rate the authors **prove for dependent text**.
- **The budget picks the protocol**: sampled chains are favored at small budgets, trees at large ones — and the protocol in turn sets how sharp the drafter should be.
- **Sharpness calibration.** Raising a drafter's probabilities to a power tunes sharpness; the best sharpness is *higher* for 8-token chains than for 256-node trees (measured across thirteen drafters in three families).

## Results

- With every choice fixed before testing, a sharpness calibrated for a **256-node tree** costs **under 1% more target calls** on an 8-node tree than recalibrating — but **3–7% more** on an 8-token sampled chain. (So tree-calibrated sharpness is a safe default; chain workloads need their own.)
- On three larger Qwen3 and Gemma drafters, sharpness chosen from just **ten calibration responses** cuts the tree's target calls on held-out responses by **10–14%** over the untempered drafter.
- In **vLLM** with a Llama-3.2-1B draft model at temperature 1.5: sampled drafting runs **1.94× faster** than autoregressive decoding, while default greedy drafting runs *slower*.

**Bottom line:** drafters should be evaluated *at their serving budget* and tuned for that budget's protocol — not ranked by a single budget-agnostic score.

## Relevance to Our Domain

A theoretical grounding for the KB's speculative-decoding notes (SpecSearch, Callo, CPA): it explains *why* draft quality is budget-relative and gives a concrete, cheap calibration procedure (10 responses) that yields 10–14% fewer target calls. The "temperature-1.5 sampled drafting beats both autoregressive and default greedy in vLLM" result is a directly actionable serving configuration.

## References

- Paper: https://arxiv.org/abs/2612.04869
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.04869
