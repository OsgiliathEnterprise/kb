---
title: 'All Gates Green: What Automated Checks Catch and Miss in an LLM Engine for
  Early-Stage Product Innovation'
diataxis: Explanation
domain: ai-machine-learning
topic: agent-architecture
source: arXiv (2612.40769)
source_url: https://arxiv.org/abs/2612.40769
date: 2026-12-24
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- explanations
---
# All Gates Green: What Automated Checks Catch and Miss in an LLM Engine for Early-Stage Product Innovation

## Overview

This paper examines a common assumption in multi-step LLM systems: if every automated gate passes, the final report or decision is probably sound. A case study of an early-stage product-innovation engine shows a sharper distinction between checking the form of an artifact and checking the meaning of its claims.

## Problem Statement

A pipeline can research a market, generate product concepts, rank them, and write a report with little supervision. Gates between steps are useful for catching malformed or missing items, but a passing gate does not by itself establish that the underlying conclusion is correct. The paper asks what automated checks actually certify when they compare different kinds of evidence.

## Key Contribution

- The study combines run logs, two completed reports, LLM-assisted claim audits, and deliberate fault injection.
- It separates faults of form or existence from faults of meaning, such as wrong units, reversed comparisons, and evidence attached to the wrong claim.
- It identifies cases where a gate's own comparison set or target is weaker than its author assumed.

## Technical Approach

The authors inspect six runs and audit two reports that passed every blocking gate. Two LLM auditors flag claims, and a second LLM checks those flags against records from the run. Fault injection then measures which injected defects the deployed gates detect. The paper also compares these results with stricter deterministic gates.

## Results

- Across six runs, gates returned results 765 times and sent work back 81 times, mostly for missing or malformed items.
- In the report audit, 46 errors were confirmed, including 17 serious enough to change a reader's decision.
- Deployed gates caught 629 of 691 injected form/existence faults, but only 3 of 2,862 injected meaning faults.
- Stricter deterministic gates caught 43% of injected report faults yet only 2 of the 46 real errors.
- Each LLM auditor used under 1% of the tokens in the run it audited.

## Relevance to Our Domain

The note reinforces a central agent-engineering principle: a verification gate should be named for the property it compares, tested with known-bad inputs, and not treated as proof that a conclusion is right. This is especially important for harnesses that chain retrieval, generation, ranking, and reporting.

## References

- Paper: https://arxiv.org/abs/2612.40769
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.40769?fields=title,citationCount,year
- Code and data: https://github.com/qiuyiwu1989-star/all-gates-green
