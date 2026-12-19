---
title: Full-parameter Extraction of GPT-2
diataxis: Explanation
domain: security-privacy
topic: model-provenance
source: 'arXiv: Full-parameter Extraction of GPT-2 (arXiv:2612.10948)'
source_url: https://arxiv.org/abs/2612.10948
date: 2026-12-07
keywords:
- knowledge-base
- model-provenance
- security-privacy
- explanations
---
# Full-parameter Extraction of GPT-2

*Shi Tang, Sunan Wang. arXiv:2612.10948 (cs.CR; cs.LG), submitted 2026-12-07.*

## Overview
This paper demonstrates the first complete, functionally equivalent extraction of a real transformer LM — GPT-2 small (124M parameters, 12 blocks, 144 attention heads, 36,864 GELU neurons) — from query access alone. With 750M queries and roughly 15 hours on a single A100, the authors recover *every* parameter in canonical form, not just an approximation.

## Problem Statement
Model-extraction attacks have historically either (a) distilled behavioural clones (functionally similar, architecturally unknown) or (b) recovered weights only for toy/simplified models under strong access assumptions. Whether a production-scale transformer's full canonical parameter set could be recovered from API-style access was open.

## Key Contribution
- **Full canonical recovery**: all parameters extracted, including the readout for all 50,257 tokens and all 1,024 position vectors, with every head and neuron identified in its correct block.
- **Access model**: the attacker chooses input vectors *after* the embedding layer and receives float64 logits at the last position — a strong but precisely stated oracle assumption.
- **Precision**: relative parameter error ≤ 5.5e-7 (attention heads), ≤ 8.7e-5 (neurons).
- **Behavioural equivalence**: on 204,800 real-text positions, the extracted model predicts the identical next token as GPT-2 small at *every* position; perplexity 29.02 vs 29.02, relative difference 2.2e-7.
- **Cost profile**: 7.5×10⁸ queries, ~15 h on one A100 — within reach of a well-resourced adversary, not a nation-state-only capability.

## Technical Approach
The attack proceeds by peeling the network layer-by-layer using the post-embedding input oracle: controlling inputs after the embedding removes the tokenizer/embedding confound, and float64 last-position logits give numerically exact signals for solving the per-block linear and GELU-activation structure. The recovery is "functionally equivalent" in the strongest sense — same architecture, same canonical weights, correct placement of every head/neuron.

## Results
- Next-token agreement: 204,800/204,800 positions on real text.
- Perplexity match: relative error 2.2×10⁻⁷.
- Head/neuron relative errors: ≤5.5×10⁻⁷ / ≤8.7×10⁻⁵.

## Relevance to Our Domain
This sets a concrete upper bound on what a determined extractor can achieve against open-weight-class models and, by extension, argues that API providers of *proprietary* transformers should assume full-parameter theft is feasible if attackers can choose internal activations — a strong oracle, but one worth stress-testing against real serving stacks. For model provenance and IP enforcement, behavioural fingerprinting and watermarking must now be judged against an adversary holding bit-near-exact weights. Complements our notes on model equality testing (arXiv 2612.11470) and watermark validity (arXiv 2611.41706).

## References
- Paper: https://arxiv.org/abs/2612.10948
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.10948
