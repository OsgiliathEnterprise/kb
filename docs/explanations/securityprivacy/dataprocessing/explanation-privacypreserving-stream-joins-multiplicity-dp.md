---
title: Privacy-Preserving Stream Joins — Differential Privacy with Multiplicity Protection
diataxis: Explanation
domain: security-privacy
topic: data-processing
source: 'arXiv: Privacy-Preserving Stream Joins (arXiv:2612.29270)'
source_url: https://arxiv.org/abs/2612.29270
date: 2026-12-19
keywords:
- knowledge-base
- data-processing
- security-privacy
- explanations
---
# Privacy-Preserving Stream Joins: Differential Privacy with Multiplicity Protection

## Overview
Hsu, Sadok, Kalember, Haeuperlein & Zhan (Johns Hopkins + Google, Dec 2026; accepted as a short paper at IEEE ICDE 2027) present the first framework for computing **joins over data streams with differential privacy that also protects tuple multiplicity** — preventing an attacker from inferring how many matching records each join key has.

## Problem Statement
Stream joins are the most vulnerable operator in privacy-preserving stream processing: every output tuple leaks which keys match, and the *volume* of outputs per key directly exposes join multiplicities. Existing solutions cover fragments of the problem — incremental view maintenance gives efficient stream joins but no privacy; DP stream analytics protects aggregates but not joins; secure computation hides content but imposes prohibitive overhead. No prior work gave DP stream joins with multiplicity protection.

## Key Contribution
- **NLJ-L4**: a nested-loop join that enforces DP including multiplicity protection — deliberately chosen over hash joins, which cannot hide per-key multiplicities because output volume follows bucket size.
- **Formal DP analysis** for the unbounded-stream setting, handling the cumulative privacy-loss accounting that stateful join state implies.
- **DPOnlineJoinOpt**: a dynamic-programming optimizer that minimizes padding overhead — choosing which joins to pad, when, and how much — since naive padding costs explode multiplicatively in multi-join query plans and saturate downstream operators with dummy tuples.

## Technical Approach
The join pads outputs toward a key-independent distribution so an observer cannot distinguish rare from frequent matches. The optimizer treats padding placement in a query plan as a DP problem: given per-operator sensitivity and privacy budgets, it selects padding strategies minimizing expected overhead subject to the joint privacy guarantee. Utility is measured against a utility-optimal baseline, and the paper proves properties of that baseline to bound the optimizer's gap.

## Results
Experiments show DPOnlineJoinOpt runs **up to ~63× faster** than baseline padding approaches while achieving query utility **near the utility-optimal bound** — i.e., the padding tax, not the privacy mechanism itself, is where efficiency is won or lost.

## Relevance to Our Domain
Our data-engineering and privacy notes cover streaming analytics and data contracts; this closes a gap — joins are the leakiest operator in shared/streaming pipelines (cohort matching, cross-org enrichment). It gives a concrete threat model (multiplicity inference) that standard "DP on aggregates" guidance misses, and shows optimizer-level padding control is the practical path to usable DP joins.

## References
- Paper: https://arxiv.org/abs/2612.29270 (5 pages, ICDE 2027 short)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.29270?fields=title,citationCount,year
- Related: [[explanation-syntheticdataforprivacyengineering]], [[explanation-dataprivacyfundamentals]]
