---
title: 'LLM as a Privacy Agent: Investigating Interdependent Privacy Decisions'
diataxis: Explanation
domain: security-privacy
topic: llm-privacy
source: 'arXiv: LLM as a Privacy Agent: Investigating Interdependent Privacy Decisions
  (arXiv:2612.31206)'
source_url: https://arxiv.org/abs/2612.31206
date: 2026-12-22
keywords:
- knowledge-base
- llm-privacy
- security-privacy
- explanations
---
# LLM as a Privacy Agent: Investigating Interdependent Privacy Decisions

**Authors:** Wesley H. Kwan , Fabiha Neaz , Dev Mayank Thakkar , Rakibul Hasan

**Venue:** Under review (arXiv comments): 19 pages, 6 tables, 5 figures; subjects cs.CR, cs.AI, cs.CY and cs.HC.

## Overview

This paper studies LLMs as agents that make data-sharing decisions on behalf of owners. It focuses on **interdependent privacy (IDP)**: a person's privacy can be affected not only by their own decisions but also by other people's data-sharing behavior. The benchmark contains **1,620 vignettes** with matched IDP and non-IDP conditions and systematically varied contextual factors.

## Problem Statement

- Privacy decisions involving several data subjects cannot be evaluated only from the owner's individual perspective.
- Contextual factors may change whether a model makes a conservative or permissive decision.
- Persona prompting may help align model decisions with a principal's preferences, but its effect needs controlled evaluation.

## Key Contribution

- **1,620 real-world data-sharing vignettes** in matched IDP and non-IDP pairs.
- Systematic variation of contextual factors and their interactions.
- Evaluation of **four open-weight, instruction-tuned LLMs** under a baseline and four personas representing different attitudes toward others' privacy.
- Analysis of whether personas can align decisions with users' privacy preferences.

## Technical Approach / Benchmark Structure

1. Construct matched IDP and non-IDP vignettes for real data-sharing scenarios.
2. Vary contextual factors systematically.
3. Evaluate four open-weight instruction-tuned models.
4. Compare the baseline condition with four privacy-related personas.
5. Analyze whether models are privacy-conservative and whether they respond appropriately to context and persona.

## Results

- LLMs were **generally privacy-conservative** in the evaluated conditions.
- They showed nuanced understanding of contextual factors and of how those factors and their interactions affected decisions.
- The study indicates that personas can be used to steer decisions toward principals' privacy preferences.

## Relevance to Our Domain

This is a useful reference for LLM privacy evaluation because it treats privacy as a multi-party property rather than an individual classification problem. For agent design, matched IDP/non-IDP vignettes and persona controls provide a concrete evaluation pattern; the qualitative findings should not be generalized beyond the four evaluated models and benchmark conditions.

## References

- Paper: https://arxiv.org/abs/2612.31206
- PDF: https://arxiv.org/pdf/2612.31206
- DOI: https://doi.org/10.48550/arXiv.2612.31206
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.31206
