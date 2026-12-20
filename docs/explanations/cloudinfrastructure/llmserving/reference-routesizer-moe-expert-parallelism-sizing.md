---
title: 'RouteSizer: Sizing Wide Expert Parallelism from Routing Statistics in MoE
  Inference'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: arXiv (2612.28236)
source_url: https://arxiv.org/abs/2612.28236
date: 2026-12-20
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# RouteSizer: Sizing Wide Expert Parallelism from Routing Statistics

## Overview
Production MoE serving stacks hard-code several sizing constants — expert redundancy factor, routing-statistics window, parallelism width — as empirical constants tuned per deployment. RouteSizer replaces that folklore with predictions computed from recorded routing statistics: it estimates the load of the **busiest rank** (the straggler every layer waits on), the number of distinct experts a rank touches, and provable bounds on the replication needed for load balance. This note is the lookup summary of which deployed constant depends on which routing statistic, and where the predictions break.

## Problem Statement
Wide expert parallelism spreads experts over many GPUs; per-layer step time is set by the busiest rank. Operators choose redundancy/width/windows by rule of thumb, over- or under-provisioning with no way to predict the consequence before deployment.

## What RouteSizer Predicts (validated claims)
| Quantity | Prediction method | Validation outcome |
|---|---|---|
| Busiest-rank excess load | Monte Carlo over calibration routing distribution | Within a few % on split-half check; frozen checks held on 5 further model–corpus pairs (2 models) and all 3 corpora of a third |
| Distinct experts touched per rank | Routing statistics | Within 2 % in every cell of the five validated pairs; **failed** on one corpus of the third model |
| Redundant experts needed for balance | Two-sided bound | Bounds balance from both sides; quantifies extra redundancy forced by engines' even-splitting constraint |
| Statistics window length | Document-count vs step-count analysis | Windows count **documents more than steps**; longer documents help more than a frozen rule assumed |
| Occupancy forms | Calibration distribution shape | Transfers to the inference engine |

Models used: **Qwen3-30B-A3B, OLMoE-1B-7B, gpt-oss-20b** over three corpora, validated on recorded routes and in an inference engine.

## Known Failure Modes / Limits (from the paper's ledger)
- **Corpus match is mandatory**: calibrating on one corpus and serving another stayed within the frozen band on only **3 of 18** ordered corpus pairs.
- A **fixed replication margin failed on code prompts** for two of the three models.
- **Width selection** and the **rearrangement period** cannot be derived from route statistics alone — they need additional signals.
- **Cross-node transfer of the step-time law remains open**.

## How To Use It
1. Record routing statistics from served (or representative) traffic on the *same corpus family* you will serve.
2. Run the Monte Carlo busiest-rank estimate; split-half check before trusting it.
3. Read the paper's constant-to-statistic table to replace each hard-coded constant (redundancy, statistics window, occupancy forms) with its predicted value.
4. Keep empirical margins for width and rearrangement period; re-validate per workload domain (code prompts are a documented counterexample).

## Relevance to Our Domain
Our LLM Serving notes cover MoE deployment (hybrid offload, EP scheduling); RouteSizer is the capacity-planning companion reference: it turns "set redundancy to 1.5" folklore into measurable routing statistics with explicit failure conditions.

## References
- Paper: https://arxiv.org/abs/2612.28236 (Dezhen Lu; Runguo Li; Zixiang Ni; Yuchen Tang; Jiaxing Yang — 12 pages, submitted to IEEE)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.28236
- Related: [[explanation-hiding-moe-allreduce-cpu-experts]]
