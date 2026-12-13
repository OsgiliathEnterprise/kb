---
title: Linear? Representation? Hypothesis?
diataxis: Explanation
domain: ai-machine-learning
topic: interpretability
source: 'arXiv: Linear? Representation? Hypothesis? (arXiv:2612.06321)'
source_url: https://arxiv.org/abs/2612.06321
date: 2026-12-05
keywords:
- knowledge-base
- interpretability
- ai-machine-learning
- explanations
---
# Linear? Representation? Hypothesis?

## Overview
The "linear representation hypothesis" (LRH) is invoked across interpretability studies with different, often implicit assumptions about what "linear" and "representation" actually mean — so studies claiming to test the LRH may be testing different hypotheses. This paper builds a framework that organises these claims into seven categories with explicit assessment criteria for each, clarifying when results speak to the same claim and when they address different questions.

## Problem Statement
A high linear-probe accuracy is commonly cited as evidence that a concept is "linearly represented," but asymptotically any sufficiently rich feature map — including a random one — admits some linear readout. Without specifying which property (decodability, geometric structure, transfer, behavioural control…) the probe actually tests, cross-study comparisons and interventions based on probe predictions become unreliable.

## Key Contribution
- A framework organising LRH-related claims into **seven categories**, each with defined assessment criteria — building on prior work that separated decodability from linearity of representation.
- Evidence synthesis: findings broadly support **linear decodability**, while results for geometry, transfer, and behavioural control are more variable.
- Illustrative experiments on number representations in language models: accurate decoding coexists with limited transfer across prompts and with unsuccessful interventions based on probe predictions — a concrete case where "decodable" does not imply "controllable."
- A methodological tool: the framework helps contextualise existing findings and design experiments that test explicit representational claims; since many distinctions are independent of linearity, it applies beyond the LRH.

## Technical Approach
The authors decompose what a linear probe can and cannot establish: (1) decodability — a linear function reads out the property from features; (2) geometry — the relevant directions have specific structure (orthogonality, stability); (3) transfer — representations generalise across contexts/prompts; (4) behavioural control — intervening along the probed direction changes behaviour as predicted. Each category gets explicit criteria so a study's evidence can be mapped to exactly which claims it supports.

## Results
- Across surveyed evidence: linear decodability is well-supported; geometry, transfer, and behavioural-control findings are mixed.
- Number-representation experiments: probes decode accurately, but representations do not transfer across prompts and probe-guided interventions fail — showing the gap between reading out a representation and using it for control.

## Relevance to Our Domain
A needed calibration for our interpretability notes (neuron community discovery, safety-critical parameters, train-once-transfer-where): many "linear probe" results in the literature are decodability results, not evidence of linearly structured or controllable representations. Before designing interventions (activation steering, weight edits) from probe predictions, check which of the seven claim categories your probe actually validates — this paper's number-representation case is a warning that decode accuracy alone can mislead.

## References
- Paper: https://arxiv.org/abs/2612.06321
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.06321
