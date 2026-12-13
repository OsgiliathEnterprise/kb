---
title: 'Take It with a Grain of Salt: When Watermarking Undermines Uncertainty Quantification
  for LLMs'
diataxis: Explanation
domain: AI-LLM
topic: LLM-Ethics
source: 'arXiv: Take It with a Grain of Salt: When Watermarking Undermines Uncertainty
  Quantification (arXiv:2612.06243)'
source_url: https://arxiv.org/abs/2612.06243
date: 2026-12-05
keywords:
- knowledge-base
- LLM-Ethics
- AI-LLM
- explanations
---
# Take It with a Grain of Salt: When Watermarking Undermines Uncertainty Quantification for LLMs

## Overview
Regulation is pushing watermarking of LLM-generated text, but watermarks change how the model selects tokens — and that breaks uncertainty quantification (UQ), the machinery used to detect hallucinations. This paper measures the damage across four watermarking schemes and proposes a black-box fix, *echoed-salt generation*, that restores self-consistency UQ performance to near-unwatermarked levels.

## Problem Statement
UQ methods score confidence from token probabilities, self-consistency among sampled responses, or the model's self-assessment. Watermarking biases token selection, so the signals UQ relies on are altered. Two realistic settings are affected: computing confidence from watermarked token probabilities, and running repeated generations that share the same watermark key — exactly what users of commercial APIs may face, where logits are often unavailable anyway.

## Key Contribution
- Quantified degradation: under SynthID and GumbelSoft, mean AUROC over models and datasets drops by 0.05–0.09 for token-probability-based scorers and by 0.10–0.15 for self-consistency scorers.
- **Echoed-salt generation**: a black-box method that prompts the model to begin each sampled response with a distinct random string, then discards the string before scoring — no access to watermark internals required.
- Across four watermarking schemes, five open-weight LLMs, and four short-form datasets, echoed-salt restores the AUROC of self-consistency scorers to within 0.01 of standard sampling without a watermark, and recovers most of the lost AUROC on two commercial LLMs.

## Technical Approach
Self-consistency UQ works by sampling multiple responses and measuring agreement; a fixed watermark key makes samples correlated in ways that distort those agreement statistics. Echoed-salt breaks that coupling: each sample begins with an independent random prefix (the "salt"), so the watermark's effect on token selection differs per sample, restoring the diversity of unwatermarked sampling. The salt is stripped before scoring, so it never enters the confidence computation.

## Results
- Token-probability scorers: −0.05 to −0.09 mean AUROC under watermarks; self-consistency scorers: −0.10 to −0.15 (SynthID, GumbelSoft).
- Echoed-salt recovers self-consistency AUROC to within 0.01 of the unwatermarked baseline across all four watermark schemes tested.
- Partial recovery demonstrated on two commercial LLMs where token probabilities are unavailable.

## Relevance to Our Domain
A concrete compliance-interaction risk for anyone running watermarked production LLMs: hallucination-detection pipelines (core to our llm-evaluation coverage) silently degrade when watermarking is enabled, and the degradation is larger for self-consistency methods — the standard fallback when APIs don't expose logits. Echoed-salt is a deployable mitigation requiring only prompt control. Pairs with our LLM-Ethics notes on watermarking schemes (e.g., codebook multi-bit watermarking).

## References
- Paper: https://arxiv.org/abs/2612.06243
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.06243
