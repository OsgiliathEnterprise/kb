---
title: Do We Need All the Logs? Trace-Guided Pruning for Scalable Microservice Root
  Cause Analysis
diataxis: How-to Guide
domain: developer-tools-practices
topic: observability
source: 'arXiv: Do We Need All the Logs? Trace-Guided Pruning for Scalable Microservice
  Root Cause Analysis (2612.45127)'
source_url: https://arxiv.org/abs/2612.45127
date: '2026-12-29'
keywords:
- knowledge-base
- observability
- developer-tools-practices
- how-to
---
# Do We Need All the Logs? Trace-Guided Pruning

## Overview

This paper proposes a lightweight, training-free filter that uses distributed traces to choose which services' logs should be parsed during incident diagnosis. It nominates suspicious services from five trace signals and retains their logs together with those of immediate runtime neighbours.

## Problem Statement

Microservice incidents can generate far more logs than an analyst can usefully inspect. Existing logging research focuses on what to record, while this work asks which already-collected logs need analysis for a particular failure. Parsing every log can increase diagnosis cost even when the root-cause service is among a small subset.

## Key Contribution

- Selects services before log parsing using five trace signals, two of them propagation-aware.
- Includes immediate runtime neighbours of the nominated services to reduce the risk of losing relevant evidence.
- Requires no training and can be compared with random selection at the same service-retention level.
- Evaluates both root-cause retention and downstream causal-search runtime.

## Technical Approach and Procedure

1. Obtain distributed traces for the incident.
2. Apply the five trace signals to nominate suspicious services.
3. Retain logs for those services and their immediate runtime neighbours.
4. Parse the retained logs and run the downstream causal search.
5. Measure the fraction of raw lines and templates removed, root-cause retention and causal-search runtime.

The abstract does not enumerate the five signals, so this note does not infer their names or formulas.

## Results

On 1,339 failure cases in a 30-service benchmark, the filter removes approximately half of the raw log lines and log templates. It retains at least one labelled root-cause service in 95.5% of cases and reduces downstream causal-search runtime by approximately 44%, with no statistically detectable loss of diagnostic accuracy. It also outperforms random selection retaining the same number of services. Four additional datasets show recurring log reduction, although root-cause retention varies across systems.

## Relevance to Our Domain

This is a practical observability procedure for reducing log-analysis cost in microservice incidents. Its key caution is that log reduction does not guarantee the same root-cause retention rate on every system.

## References

- Paper: https://arxiv.org/abs/2612.45127
- DOI: https://doi.org/10.48550/arXiv.2612.45127
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.45127

## Grounding

Checked on 2026-12-29 against the arXiv abstract page and API record. This is an original synthesis based on the abstract; no full-text reproduction or independent result verification was attempted. Semantic Scholar citation lookup and targeted related-work searches were unavailable.
