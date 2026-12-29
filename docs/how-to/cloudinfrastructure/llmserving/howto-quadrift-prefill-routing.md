---
title: Minimizing Queueing Externality for Prefill Routing in Disaggregated LLM Serving
diataxis: How-to Guide
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: Minimizing Queueing Externality for Prefill Routing in Disaggregated
  LLM Serving (arXiv:2612.41966)'
source_url: https://arxiv.org/abs/2612.41966
date: 2026-12-25
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- how-to
---
# Minimizing Queueing Externality for Prefill Routing in Disaggregated LLM Serving

## Overview
QuadDrift is a parameter-free routing policy for the prefill stage of disaggregated LLM serving. It chooses the prefill instance where a request causes the smallest increase in a sum of squared backlogs. The approach treats each request as a contributor to queueing delay, not merely as a request waiting behind earlier decisions.

## Problem Statement
Prefill routing must balance cache affinity against load balance to reduce time to first token. A request can both wait behind an existing backlog and enlarge that backlog for subsequent requests when its tokens are uncached. Policies that consider only the waiting request miss this queueing externality.

## Key Contribution
- Models the delay a request imposes on later requests as well as the delay it experiences.
- Selects routes without predicting future arrivals or tuning per-workload parameters.
- Provides a throughput-optimality argument under a given cache state.
- Evaluates the policy on GPU testbeds and in production across hundreds of GPUs.

## Technical Approach and Procedure
1. For each candidate prefill instance, estimate the increase in the sum of squared backlogs caused by admitting the request.
2. Choose the instance with the smallest increase.
3. Keep the policy parameter-free and independent of future-arrival predictions.
4. Evaluate TTFT, supported load, and service-level objectives against baseline routers tuned separately for each workload.

## Results
- On GPU testbeds, P90 TTFT falls by up to 92.6% relative to the best per-workload baselines.
- The policy supports 1.23× higher load or meets a service-level objective 2.9× tighter.
- In production, P50, P90, and P99 TTFT decrease by 28%, 49%, and 42% relative to the previous router.

## Relevance to Our Domain
QuadDrift offers a concrete routing rule for disaggregated inference and illustrates why cache-aware load balancing should account for a request's effect on the whole queue. It is directly relevant to TTFT and SLO optimization in multi-tenant LLM serving.

## References
- Paper: https://arxiv.org/abs/2612.41966
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.41966

## Grounding
Checked on 2026-12-29 against the arXiv abstract page and API record. Metrics are those reported by the authors and were not independently reproduced. Citation-impact and related-work lookups were unavailable.
