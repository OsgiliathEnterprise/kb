---
title: 'Unison: SLO-Driven Bandwidth Scheduling for Elastic LLM Serving'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: Unison: SLO-Driven Bandwidth Scheduling for Elastic LLM Serving (arXiv:2612.16457)'
source_url: https://arxiv.org/abs/2612.16457
date: 2026-12-11
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# Unison: SLO-Driven Bandwidth Scheduling for Elastic LLM Serving

## Overview
Chen, Li, Shen, Wang, Liu, Shen, Li, Tan & Chen (arXiv:2612.16457, cs.DC/cs.NI) address a network contention problem in Model-as-a-Service platforms: GPU clusters have a fast compute network for inference but a much slower path to storage, and since inference leaves the compute network largely idle, recent systems piggyback **model weight transfers** (for scaling out replicas) on it. That traffic competes with inference traffic on the same links — inference traffic sustains the service rate of running instances, weight transfers expand future capacity. Existing systems give inference strict priority, which delays capacity expansion and hurts overall SLO attainment.

## Problem
Two SLOs — time to first token (TTFT) and time per output token (TPOT) — are jointly degraded by an either/or bandwidth policy: strict inference priority starves scaling; generous weight-transfer bandwidth degrades live traffic. The right split changes with real-time load.

## Key Contribution
- **Unison**, an SLO-aware network scheduler for scaling that dynamically reallocates bandwidth to maximise *joint* TTFT+TPOT attainment.
- **Predictive bandwidth allocation**: from real-time system state, Unison estimates how each candidate bandwidth share affects ongoing service and when a new replica would become ready to serve; it updates the scaling share online based on the predicted net increase in requests meeting both SLOs.
- **Millisecond-scale preemption**: bandwidth is reclaimed within milliseconds by bounding the number of in-flight RDMA bytes, so weight transfers can't create a tail that harms live inference.
- Implemented on **ModelExpress**; evaluated on **four real-world burst traces**.

## Results
- vs strict inference priority: up to **1.58× joint SLO attainment** in colocated serving and **1.59×** in prefill–decode disaggregated serving.
- vs state-of-the-art baselines: **1.33×** (colocated) and **1.17×** (disaggregated) improvement in joint attainment.

## Technical Approach
The core reframing: weight-transfer bandwidth is not "background traffic" but *capacity investment*, so its allocation should be optimized against the same objective as scheduling (joint SLO attainment), not subordinated to it. Two mechanisms make this safe: (1) an online estimator that scores candidate bandwidth shares by predicted net SLO-positive request throughput, and (2) an in-flight-byte bound on RDMA transfers enabling fast, deterministic reclamation.

## Relevance to Our Domain
For our LLM serving / GPU cluster notes: challenges the default "inference-first QoS" assumption and supplies a design pattern — model scaling traffic as a first-class, SLO-scored workload with hard in-flight bounds — applicable to any RDMA-attached GPU cluster doing elastic replica spin-up or weight redistribution.

## References
- Paper: https://arxiv.org/abs/2612.16457
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.16457 (unreachable at enrichment time)
- Implemented on: ModelExpress
