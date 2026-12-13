---
title: 'Refit: Model- and Workload-Driven Reconfiguration of Cross-Vendor Clusters
  for Cost-Efficient LLM Serving'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: Refit: Model- and Workload-Driven Reconfiguration of Cross-Vendor
  Clusters (arXiv:2612.15982)'
source_url: https://arxiv.org/abs/2612.15982
date: 2026-12-11
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# Refit: Model- and Workload-Driven Reconfiguration of Cross-Vendor Clusters for Cost-Efficient LLM Serving

## Overview
Prior work optimizes *where to deploy* a model on a cross-vendor cluster; Refit attacks the overlooked layer below it — **how the cluster itself should be configured** for the model and workload it will actually serve. Given a target model, its workload, an existing mixed NVIDIA/AMD cluster, and an investment budget, Refit returns the reconfiguration that maximizes serving cost-efficiency.

## Problem Statement
Existing clusters are rarely provisioned for the model/workload they host, so even optimal deployment leaves cost-efficiency on the table. Two investment paths exist and interact in ways nobody had characterized:
1. adding/removing accelerator chips;
2. upgrading/downgrading the interconnect links between existing chips.

## Key Contribution
- First characterization of both investment paths on cross-vendor clusters, showing their benefit varies by model and workload and that they interact.
- **Refit framework**: prices both paths in a single currency via a cost model, simulates each candidate reconfiguration, and picks the reconfiguration + model deployment with a two-level scheduling algorithm.

## How It Works (enriched)
- **Formulation**: maximize throughput-per-lifetime-dollar `T(C′,d)/K(C′)` subject to P90 TTFT/TPOT latency SLO, investment budget B (default $300k), and per-chip-type budgets. Objective jointly picks the reconfigured cluster C′ **and** the deployment d = (instance type prefill/decode/colocated, resource allocation, parallelism).
- **One currency = lifetime TCO**: `κ_x = acquisition + e·H·w_x` with H = 3 years continuous, e = $0.15/kWh (~$3,942 electricity per constant-kW item). Chips and links become directly comparable purchases; downgrades/removals count as zero investment.
- **Interconnect model**: per-machine links (production RoCE style) — two machines get RDMA only if **both** hold it, else TCP-class Ethernet. So link upgrades are pairwise-gated, which is why chip and link decisions interact.
- **Two-level search**: upper level explores candidate reconfigurations, lower level finds each cluster's best deployment (co-optimization matters — baselines only optimize deployment on the fixed cluster).

## Results
Across two models (dense 70B, MoE 122B), three workloads (GitHub Copilot Coding Agent, OpenSWE, WritingPrompts), and two NVIDIA+AMD cross-vendor clusters (A100/MI250; plus H200/MI300X), 10 Gbps Ethernet → 200 Gbps RoCE option:
- **+45% average (up to 70%)** serving cost-efficiency over optimized deployment on the unmodified cluster (Opt-Deploy; also beats Helix and cross-vendor DistServe in all 12 settings);
- **+12% avg (up to 38%)** over adjusting chips alone (Refit-Chips);
- **+34% avg (up to 64%)** over adjusting interconnect alone (Refit-Links).
- Example decision: 122B on Copilot workload, Cluster 2 → drop A100+MI250, add H200, upgrade links to RDMA (+56%).
- Stricter latency SLOs widen the gap (42% → 67% at 0.75× default), since Refit shifts cost-efficient chips to the limiting phase (e.g. MI300X for decode).

## Relevance to Our Domain
Capacity-planning insight for heterogeneous fleets: budget should flow jointly between accelerators *and* fabric, decided per model+workload — a decision procedure our KB's cluster-design notes (incl. QuettaSim, companion paper by overlapping authors) currently lack.

## References
- Paper: https://arxiv.org/abs/2612.15982
- Related in vault: `cloud-infrastructure/llm-serving/` (QuettaSim note), `cloud-infrastructure/gpu-compute/`
