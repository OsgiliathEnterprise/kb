---
title: DeciTrain — Decentralized Scheduling for Multi-Tenant LLM Training on Distributed
  GPU Clusters
diataxis: Explanation
domain: cloud-infrastructure
topic: gpu-compute
source: 'arXiv: DeciTrain: Decentralized Scheduling for Multi-Tenant LLM Training
  on Distributed GPU Clusters (arXiv:2612.28692)'
source_url: https://arxiv.org/abs/2612.28692
date: 2026-12-19
keywords:
- knowledge-base
- gpu-compute
- cloud-infrastructure
- explanations
---
# DeciTrain: Decentralized Scheduling for Multi-Tenant LLM Training on Distributed GPU Clusters

## Overview
Zhang, Yang, Wang et al. (Dec 2026) revisit GPU cluster scheduling for the agentic era: fleets of autonomous agents continuously launching training and adaptation jobs push multi-tenant LLM training beyond what centralized schedulers can handle. DeciTrain is a decentralized scheduler that replaces the single global placement decision with locally informed, tenant-aware placement.

## Problem Statement
Centralized schedulers (Kubernetes-style queues, Ray/Tune-style job managers) make placement from stale, sampled global state. As LLM training jobs scale in parameter count and communication frequency, this causes three compounding failures: **poor placement** (jobs land on topologically wrong nodes because the scheduler lacks cross-node observability), **resource fragmentation** (stranded partial allocations across nodes), and **cold starts** (expensive re-provisioning when jobs churn). Agentic workloads — many short-lived, interdependent jobs — amplify all three.

## Key Contribution
- A **decentralized scheduling architecture** where scheduling decisions are made near the data: nodes maintain local views enriched by neighbor exchange instead of funneling everything through a master.
- **Hybrid push-pull telemetry**: pushes for fast-changing signals (GPU utilization, failures), pulls for stable topology and inventory state — bounding staleness without flooding the control plane.
- **Tenant-aware model sharding**: placement respects tenant identity and job affinity so that model shards land on communication-cheap node sets, directly targeting the collective-communication cost of LLM training.
- **Shared KV cache across agents**: reusable key-value state shared among co-located agents/jobs cuts redundant compute during adaptation loops.

## Technical Approach
DeciTrain trades global optimality for decision locality: each scheduler agent combines its node's telemetry with a bounded gossip of neighbor state to score candidate placements for tenant jobs, while tenant-aware sharding constrains the search to topologically coherent node groups. Fault handling is likewise local — neighbor-detected failures trigger immediate re-placement without a master round-trip.

## Results
Prototype evaluation shows **up to 22% lower time-to-first-token** under agent-driven job churn versus centralized baselines, with improved cluster utilization (less fragmentation) and fewer cold starts.

## Relevance to Our Domain
Complements our Kubernetes and heterogeneous-GPU-cluster notes with the scheduling-plane perspective for agentic workloads: when job arrival is machine-generated and bursty, centralized control planes become the bottleneck. The push-pull telemetry + local placement pattern is directly transferable to our GPU cluster operations and agent-infrastructure capacity planning.

## References
- Paper: https://arxiv.org/abs/2612.28692 (14 pages, 12 figures)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.28692?fields=title,citationCount,year
- Related: [[explanation-berth-slo-preserving-gpu-sharing]], [[explanation-ineffective-occupancy-heterogeneous-gpu-clusters]]
