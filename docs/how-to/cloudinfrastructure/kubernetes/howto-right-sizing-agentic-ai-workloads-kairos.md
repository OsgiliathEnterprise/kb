---
title: An AI-Native Multi-Agent Resource Provisioning Framework for Right-Sizing Agentic
  AI Workloads on Kubernetes
diataxis: How-to Guide
domain: cloud-infrastructure
topic: kubernetes
source: 'arXiv: An AI-Native Multi-Agent Resource Provisioning Framework for Right-Sizing
  Agentic (arXiv:2612.08643)'
source_url: https://arxiv.org/abs/2612.08643
date: 2026-12-08
keywords:
- knowledge-base
- kubernetes
- cloud-infrastructure
- how-to
---
# An AI-Native Multi-Agent Resource Provisioning Framework for Right-Sizing Agentic AI Workloads on Kubernetes

## Overview

Agentic AI jobs (coding, math, science) run as long-lived pods on GPU Kubernetes clusters: a CPU/DRAM-side harness holds the tools and loop runtime, driving rounds that alternate CPU-heavy tool execution with GPU-heavy LLM inference. Footprints swing wildly within a job and across prompts/runs, and because a new task has no usage history, users declare heavily inflated requests "to be safe." The result is over-provisioning: wasted cluster energy and, under load, pods stranded pending — lower job completion throughput. KAIROS (Wang et al., IBM Research/UIUC et al.) is a four-agent K8s plugin, compatible with llm-d, that right-sizes harness pods *before scheduling* via vertical autoscaling.

## When to Use This

You operate a GPU cluster running long-running agentic workloads with a CPU-side harness + GPU inference loop pattern, and you see (a) padded resource requests at admission and (b) pending-queue stranding under load.

## Procedure (KAIROS pattern)

1. **Intercept at creation, not after.** Hook pod admission for harness pods so sizing happens *before* scheduling — post-hoc VPA react too slowly for jobs whose phases alternate fast.
2. **Predict from source code.** KAIROS's first move is distinctive: read the workload's source code to predict resource demand (the harness's own code reveals tool phases and loop structure) instead of waiting for usage history that new tasks don't have.
3. **Refine with live monitoring.** Continuously compare predicted vs observed usage during the run and update the estimate.
4. **Steer with agentic event-graph search.** An LLM-driven search over event graphs tunes the provisioning policy, closing the loop between prediction and reality.
5. **Choose your operating mode against your objective:**
   - *Energy-priority*: allow worker nodes to drop to low-power states → maximum energy savings, moderate throughput gain.
   - *Throughput-priority*: keep worker nodes in service → maximum job completion throughput at an energy premium.

## Measured Results (real GPU cluster, vs best baseline per metric)

| Mode | Cluster energy | Job completion throughput |
|---|---|---|
| Energy-priority, low load | **−24.3%** | **1.16×** |
| Energy-priority, high load | **−9.5%** | **2.19×** |
| Throughput-priority | +24.5% | **2.58×** |

## Why Naive Sizing Fails Here

Classical right-sizing assumes relatively stable profiles or enough history. An agentic round mixes tool execution (CPU/DRAM) with LLM inference (GPU) in a pattern that varies per prompt and per run, and every new task arrives without history — so users rationally over-declare, and the scheduler pays for it twice (energy + stranding). Source-code-informed prediction is the paper's answer to the cold-start problem.

## Relevance to Our Domain

Directly extends our GPU-cluster coverage (ineffective occupancy, WeaveProfiler) with the *admission-time* dimension for agent fleets: right-sizing harness pods before scheduling is where the wins are for agentic AI. If you run llm-d or similar disaggregated-serving stacks, the four-agent plugin design (predict → monitor → refine → search) is a blueprint; note the explicit energy-vs-throughput mode trade so cluster operators choose, not inherit, the policy.

## References

- Paper: https://arxiv.org/abs/2612.08643 — Wang, Tantawi, Ramani, Parthasarathy, Youssef, Wang, Zhu, Oliveira, Eilam, Li, Nahrstedt, Chen (arXiv, Dec 2026)
- Related: cloud-infrastructure/kubernetes/explanation-ineffective-occupancy-gpu-clusters.md
