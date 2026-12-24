---
title: Certainly Rational? What LLM Uncertainty Quantification Can Reveal in Strategic
  Games
diataxis: Explanation
domain: ai-machine-learning
topic: llm-evaluation
source: 'arXiv: Certainly Rational? What LLM Uncertainty Quantification Can Reveal
  in Strategic Games (arXiv:2612.37656)'
source_url: https://arxiv.org/abs/2612.37656
date: '2026-12-24'
keywords:
- knowledge-base
- llm-evaluation
- ai-machine-learning
- explanations
---
# Certainly Rational? What LLM Uncertainty Quantification Can Reveal in Strategic Games

## Overview

The paper evaluates whether LLM uncertainty quantification reveals individual rationality and collective outcomes in strategic games. It compares self-consistency, reflexive assessment, and token probabilities across nine classical game families and five open-weight LLMs.

## Main findings

- Self-consistency in strategy space predicts best responses to specified opponent strategies with a mean AUROC of 0.89.
- Averaged across two players, it predicts whether they reach a Nash equilibrium with a mean AUROC of 0.81 in single-turn games.
- In repeated games, the corresponding mean AUROC rises from 0.82 in the first round to 0.89 in the fifth.
- In common-value auctions, self-consistency can decrease as bidders receive more information. Uninformed bidders exhibit higher self-consistency than informed bidders, and an additional public signal further reduces it.
- Among LLM bidders with the same information, self-consistency predicts whether a bidder correctly estimates the expected value of the auctioned item given its information, with a mean AUROC of 0.88.

## Interpretation

The authors conclude that LLM uncertainty can reveal both individual rationality and collective strategic outcomes, while greater self-consistency need not imply an informational advantage. This distinguishes confidence as a prediction signal from confidence as evidence of better information.

## Bibliographic details

- **Authors:** Dylan Bouchard and Huiwen Hu
- **Submitted:** 22 December 2026 (v1)
- **Subjects:** Computer Science and Game Theory (cs.GT); Computation and Language (cs.CL)
- **DOI:** https://doi.org/10.48550/arXiv.2612.37656
- **Full text:** https://arxiv.org/html/2612.37656v1

## References

- https://arxiv.org/abs/2612.37656
- https://doi.org/10.48550/arXiv.2612.37656
- https://arxiv.org/html/2612.37656v1
