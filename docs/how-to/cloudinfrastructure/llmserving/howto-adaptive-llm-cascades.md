---
title: Trading Off Autonomy and Learning with Adaptive LLM Cascades
diataxis: How-to Guide
domain: cloud-infrastructure
topic: llm-serving
source: arXiv (2612.45373)
source_url: https://arxiv.org/abs/2612.45373
date: '2026-12-29'
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- how-to
---
# Trading Off Autonomy and Learning with Adaptive LLM Cascades

## Overview

This paper studies an online cascade made of a large teacher model and a small student model. A router decides, query by query, whether the teacher is needed. Whenever the teacher is used, the system also updates the student from that interaction and keeps adapting the router. The resulting system is non-stationary: both routing and the student change as new traffic arrives. The design explicitly trades overall service quality against the autonomy of the small model, which is relevant when computation should remain local for privacy reasons.

## Problem Statement

A fixed router and a one-time distillation step cannot easily follow changing query distributions. Sending every request to a large model improves quality but increases cost and reduces local autonomy; sending every request to a small model preserves autonomy but can lose quality. The paper frames this as a routing and learning problem under non-stationary streams, including the case where only API access to the teacher is available.

## Key Contribution

- Models teacher selection as a contextual-bandit routing problem.
- Continuously updates both the router and the student rather than treating deployment as a static configuration.
- Uses teacher interactions for distillation, including operation without access to teacher logits.
- Evaluates the trade-off between service performance and small-model autonomy on several non-stationary data streams.

## Technical Approach and Procedure

1. Observe incoming queries and their context.
2. Let the contextual-bandit router choose whether to invoke the teacher.
3. When the teacher is invoked, use that interaction to update the student through distillation.
4. Continue updating the router as new stream distributions appear.
5. Measure the resulting Pareto trade-off between overall performance and student autonomy.

The abstract reports effective operation on several non-stationary stream distributions and says the method can advance Pareto efficiency even when teacher logits are unavailable. It does not provide a single universal routing policy or a numerical result that should be transferred to other serving stacks.

## Results

The authors report that the adaptive cascade balances the competing incentives and significantly improves Pareto efficiency relative to the evaluated alternatives. The abstract is qualitative about the magnitude of the gains; no benchmark table is reproduced here.

## Relevance to Our Domain

This is directly relevant to LLM serving and privacy-aware inference: routing can be treated as an online control problem, and local autonomy can be an explicit objective rather than an implicit deployment detail. The paper also motivates evaluating routing and student updates together on changing workloads.

## References

- Paper: https://arxiv.org/abs/2612.45373
- DOI: https://doi.org/10.48550/arXiv.2612.45373
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.45373

## Grounding

Checked on 2026-12-29 against the arXiv abstract page and API record. This is an original synthesis based on the abstract; no full-text reproduction or independent result verification was attempted. Semantic Scholar returned HTTP 429, and targeted web_search and SearXNG queries returned no usable related-work results.
