---
title: 'SnowballCost: A Systematic Measurement of the Impact of Ultra-Long Responses
  on Large Language Model Inference Services'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: SnowballCost: A Systematic Measurement of the Impact of Ultra-Long
  Responses (arXiv:2611.37527)'
source_url: https://arxiv.org/abs/2611.37527
date: 2026-11-30
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# SnowballCost: A Systematic Measurement of the Impact of Ultra-Long Responses on Large Language Model Inference Services

## Overview

A systematic measurement framework for what ultra-long responses cost LLM inference services, across serving engines, models, and GPU configurations. From the measurements it derives a calibrated **inference cost model** with two derived threshold lengths. Accepted to Findings of EACL 2027 (19 pages, 9 figures, 11 tables; arXiv:2611.37527, cs.CL, 27 Nov 2026). Framework, request traces, and analysis scripts: https://github.com/fengxijia/SnowballCost

## Cost Model — Parameters and Thresholds

- **Coefficient determinants**: the cost model's coefficients are set by (1) model architecture, (2) GPU specifications, and (3) serving engine. Consequence: one calibration carries over to other deployments of the same triple — you do not re-measure per workload.
- **Threshold 1 — linearity break**: the response length at which a linear cost estimate fails (cost grows super-linearly beyond it).
- **Threshold 2 — profitability break**: the response length at which a request stops being profitable for the provider.

## Key Measured Findings

| # | Finding | Detail |
|---|---------|--------|
| 1 | Super-linear growth at extreme lengths | Even optimized engines (vLLM, SGLang) show super-linear inference-time growth at response lengths up to **1M tokens** |
| 2 | Co-serving impact on normal traffic is small | Normal requests served alongside ultra-long ones are only slightly affected; their SLO attainment barely changes |
| 3 | Ultra-long requests degrade *themselves* and linger | They take longer to generate each token as output grows, and a few occupy provider GPUs long after the normal traffic has finished |
| 4 | Unprofitable-before-completion | An ultra-long response can become unprofitable **before it completes** — threshold 2 is crossed mid-generation |

## Why It Matters (reference notes)

- Under autoregressive decoding, generating a response costs more than proportionally to its length; the "snowball" is the compounding of per-token cost growth against fixed pricing.
- The asymmetry in finding 2 is the scheduling insight: the damage from ultra-long responses is not interference with neighbors (continuous batching largely absorbs it) but self-degradation plus GPU occupation time — which is what makes them unprofitable.
- For operators: threshold 1 tells you where linear pricing/estimation models stop being valid; threshold 2 gives a concrete output-length cap at which requests should be priced differently or rejected.

## Relevance to Our Domain

- Pairs with our *Measuring and Charging for Retained Context* reference (context-side economics) — SnowballCost is the output-side counterpart: retained context charges input, this model charges generation length.
- Informs fairness/isolation work (eFAIR, token-latency fairness): since SLO attainment of co-served normal traffic barely changes, per-request isolation for long outputs may be less necessary than pricing/length caps.
- Relevant to batch-makespan and preemption notes: lingering ultra-long requests are exactly the tail that makespan-oriented schedulers target.

## References

- Paper: https://arxiv.org/abs/2611.37527
- Code/traces: https://github.com/fengxijia/SnowballCost
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.37527
