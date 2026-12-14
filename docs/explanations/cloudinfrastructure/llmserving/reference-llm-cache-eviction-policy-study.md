---
title: Which Eviction Policy Should an LLM Cache Use? — A Systematic Study Across
  Workloads, Capacities, and Encoders
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: arXiv
source_url: https://arxiv.org/abs/2608.20280
date: 2026-08-20
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# Which Eviction Policy Should an LLM Cache Use?

## Overview

Semantic caches reuse an LLM response when the incoming query embedding is near a cached query, but the candidate eviction policies have rarely been compared under a single protocol. This study uses the CLEVER harness to evaluate FIFO, LRU, LFU, ARC, GDSF, a single-pass streaming adaptation of SISO, and a semantic-redundancy policy across three ordered, deduplicated query corpora, three cache capacities, and two encoders. It then explains *why* the policies barely differ, and audits whether the raw hit rates are even meaningful.

## Problem Statement

- Eviction policies for semantic LLM caches had never been compared under one controlled protocol
- It was unclear whether geometry-aware (semantic-redundancy) eviction beats classical frequency/recency policies
- Raw semantic-cache hit rates may overstate real benefit if cached answers are not actually substitutable

## Key Contribution

- **Unified comparison**: FIFO, LRU, LFU, ARC, GDSF, streaming SISO, and semantic-redundancy eviction, all under one protocol (CLEVER) across 3 corpora × 3 capacities × 2 encoders (18 settings)
- **Headline negative result**: no evaluated policy improves on LFU by more than **0.041 percentage points** in any of the 18 settings
- **Conditional packing result** explaining the missing upside: under exact lookup with insert-on-miss, a newly inserted entry cannot have a resident neighbor within the hit radius — so a geometry-aware eviction rule receives almost no new redundancy signal
- **Hit-quality audit**: at MiniLM's median nearest-neighbor threshold, only **2.1–3.9%** of sampled LMSYS/QQP hits are judged answer-substitutable, collapsing raw hit rates of 51–60% into quality-adjusted rates of **1.1–2.2%**
- **Non-transferable thresholds**: embedding-similarity thresholds do not transfer between embedding models (cross-encoder study)

## Technical Approach

1. Run all eviction policies through the CLEVER protocol on three ordered, deduplicated query corpora
2. Sweep three cache capacities and two encoders (18 settings total)
3. Derive the conditional packing result (exact lookup + insert-on-miss ⇒ no resident neighbor within the hit radius at insert time)
4. Audit hit quality with a cross-encoder: judge answer substitutability of sampled hits
5. Test threshold transfer across embedding models

## Results (reference table)

| Setting | Finding |
|---|---|
| Best policy delta vs LFU | ≤ 0.041 pp in all 18 settings |
| FIFO vs LFU (tight capacity) | trails by up to 8.67 points |
| Streaming SISO vs LFU (tight capacity) | trails by up to 8.55 points |
| Quality-adjusted hit rate (LMSYS, QQP) | 1.1–2.2% (from raw 51–60%) |
| Answer-substitutable hits at median NN threshold | 2.1–3.9% |
| Threshold transfer across encoders | does not transfer |

**Practical default**: LFU is the strongest simple default under this protocol; deployment decisions should first establish answer validity, then test sub-point policy differences with exact search.

## Robustness checks & stated limits (added 2026-12-14, verified against arXiv v2)

- **Randomized arrival orders + exact index**: rerunning all 18 settings on 5 random permutations per corpus raises the bound on gains over LFU from 0.041 pp to **0.089 pp** (GDSF on QQP); the exact (non-HNSW) index adds ≤ 0.11 pp to any policy. Differences below ~0.05 pp should not be read as a policy ordering.
- **Threshold is an encoder-specific operating point**: reusing MiniLM's threshold under gte-base makes every request a hit with zero evictions; after recalibration, LFU's absolute hit rate shifts +19.0 pp (LMSYS) / −4.6 pp (QQP).
- **MOSS (clustered workload) inversion**: every policy hits 97.6%, yet only 24.7–27.0% of sampled hits are answer-substitutable (quality-adjusted 24.1–26.4%); streaming SISO — worst on raw hits elsewhere — attains the highest judged-YES rate there.
- **Five validity limits**: exact-duplicate removal (35% of LMSYS first utterances were repeats — excluded); permuted reruns are not independent traces; prefill ≠ continuous warmup; HNSW approximation cost; single 8B judge family with no human check on LMSYS/MOSS verdicts.
- Semantic-redundancy policy costs 3.4–5.9× LRU's per-query time and never beats LFU by more than 0.009 pp — a concrete argument against geometry-aware eviction under insert-on-miss semantics.

## Relevance to Our Domain

This is lookup material for the LLM Serving topic in the KB:

- **LFU as the default**: if you run a semantic cache, LFU is the defensible simple starting point — exotic geometry-aware eviction has not shown measurable gains under a controlled protocol
- **The packing result is the "why"**: exact lookup + insert-on-miss structurally starves geometry-aware evictors of redundancy signal — a design insight that applies to any similarity-based cache
- **Audit hit quality before trusting hit rates**: raw semantic-cache hit rates can be an order of magnitude higher than answer-substitutable hit rates; any cache cost model should use quality-adjusted rates
- **Don't reuse thresholds across encoders**: similarity thresholds are encoder-specific — recalibrate when you change the embedding model

## References

- Paper: https://arxiv.org/abs/2608.20280
- HTML (v2): https://arxiv.org/html/2608.20280v2
- PDF: https://arxiv.org/pdf/2608.20280
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2608.20280
