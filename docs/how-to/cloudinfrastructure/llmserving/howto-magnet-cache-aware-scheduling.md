---
title: Magnet — cache-aware push-and-pull scheduling for serverless inference
diataxis: How-to Guide
domain: cloud-infrastructure
topic: llm-serving
source: arXiv
source_url: https://arxiv.org/abs/2612.39965
date: 2026-12-23
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- how-to
---
# Magnet: Cache-Aware Push&Pull Scheduling for Serverless Inference

## Overview
Magnet is a scheduling framework for serverless, stateful, compute-intensive applications. It combines a hybrid push&pull model to maintain continuous resource utilization with a pluggable cache-affinity routing abstraction for state-aware request routing. The paper specializes these workload-agnostic primitives for LLM inference and also evaluates two other stateful workloads while preserving standard Function-as-a-Service semantics.

## Problem Statement
A rigid event-driven invocation model limits serverless platforms for complex applications that benefit from state-aware scheduling. Standard push-only invocation can underutilize resources, while request routing that ignores cache affinity can increase latency and reduce cache reuse.

## Key Contribution
- Introduces hybrid push&pull scheduling to maximize continuous resource utilization.
- Provides a pluggable cache-affinity routing abstraction for fine-grained, state-aware routing.
- Keeps the primitives workload-agnostic and specializes them for LLM inference.
- Demonstrates generality on two additional stateful workloads without changing standard FaaS semantics.

## Procedure
1. Combine push and pull invocation so that serverless resources remain continuously utilized rather than relying only on event-driven activation.
2. Attach the pluggable cache-affinity routing layer and route requests according to the state and cache location they need.
3. Specialize the scheduling primitives for LLM inference and measure time-to-first-token, end-to-end latency, and cache-hit ratio.
4. Compare against push-only invocation and a specialized LLM router under equivalent workload conditions.
5. Test the same primitives on other stateful workloads to check whether the approach generalizes beyond LLM serving.

The abstract presents the architectural procedure rather than a complete deployment recipe; implementation details are available through the paper's source-code and experimental-data archive.

## Results
- Time-to-first-token is reduced by up to 26.55% over a specialized LLM router.
- End-to-end latency is reduced by 91.5% at 100 requests per second over push-only invocation in a serverless coordination service.
- Cache-hit ratio improves by 1.6–2.7× in a social-network microservice.

These improvements are workload-specific measurements, not guaranteed gains for every serverless inference deployment.

## Relevance to Our Domain
Magnet is relevant to LLM serving and serverless infrastructure because it joins request scheduling with cache affinity. It provides a concrete pattern for preserving FaaS semantics while addressing stateful inference latency and resource utilization.

## Experimental and artifact details

- In the ServeGen four-node gpt-oss-20b experiment, cache-aware routing achieved 254.23 ms TTFT versus 1,116.32 ms for serverless and 1,479.79 ms for always-miss routing; end-to-end latency increased by 62.0% and 80.5% over cache-aware for serverless and always-miss, respectively. Cache-hit ratios were 56.35%, 34.74%, and 27.90%.
- The ablation shows that pull scheduling reduces TTFT by 88.41% relative to only-push precise routing; adding precise cache-aware routing gives a further 17.08% reduction relative to least-loaded routing.
- The Zenodo artifact is about 35.6 GB; the repository code is MIT-licensed and the data are CC BY 4.0. Treat the artifact size as a reproduction constraint.

## References
- Full text: https://arxiv.org/html/2612.39965v1
- Repository: https://github.com/DispersaLab/Magnet
- Paper: https://arxiv.org/abs/2612.39965
- Source and experimental data: https://doi.org/10.5281/zenodo.25283610
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.39965?fields=title,citationCount,year (citation count unavailable; extraction backend unavailable)
