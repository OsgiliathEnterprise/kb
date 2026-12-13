---
title: "FuxiElastic — Elastic Resource Management for Multi-Tenant Serverless at Alibaba Scale"
diataxis: Explanation
domain: cloud-infrastructure
topic: finops
source: "arXiv"
source_url: "https://arxiv.org/abs/2612.16813"
arxiv_id: "2612.16813"
date: 2026-12-13
keywords:
- knowledge-base
- Serverless
- Cloud Infrastructure
- Resource Scheduling
- explanations
visibility: public
---

# FuxiElastic: Production Elastic Resource Management for Multi-Tenant Serverless (Alibaba MaxCompute)

## Overview

FuxiElastic is the resource-scheduling service behind Alibaba Cloud MaxCompute's serverless offering, distilled from long-term production operation. It attacks three recurring failure modes of serverless clusters — dynamic user workloads, high scaling overhead, and SLA-violating unexpected failures — by integrating **adaptive quota management**, **efficient resource scaling**, and **proactive SLA guarantees** into one control plane. It is a rare end-to-end, production-validated account of how a hyperscaler keeps a multi-tenant serverless fleet both utilized and SLA-compliant.

## Problem Statement

Serverless sells itself on elasticity, but at fleet scale the provider absorbs the pain: user demand is bursty, booting compute is slow and costly, and hardware/software failures silently break completion-time promises. Naive per-tenant static quotas waste capacity; aggressive overselling breaks SLAs; slow ECS scaling turns bursts into queueing delays.

## Architecture: Three Integrated Mechanisms

1. **Adaptive multi-tenant quota management**
   - Red-black-tree-backed **max-min fairness** allocator for fast, fair allocation.
   - **Adaptive maximum-quota recommendations** plus automatic quota adjustment — tenants get headroom sized from observed behavior, not manual contracts.

2. **Efficient scaling on ECS**
   - **Image-based fast scaling** (boot from pre-baked images instead of cold provisioning).
   - **Minimum lifetime control** on instances to stop thrash (create/destroy oscillation wastes both money and scheduler bandwidth).
   - **Request smoothing** so bursts don't translate 1:1 into scaling storms — supporting elastic distributed data processing underneath.

3. **Proactive SLA guarantees**
   - **Quota-satisfaction-based SLA definition** — the SLA is stated in terms tenants can observe (did I get my quota when needed), not internal metrics.
   - **SLA-aware overselling**: sell beyond nominal capacity only where the statistical profile shows it is safe.
   - **Dynamic real-time resource compensation** during cluster failures — re-place capacity proactively so expected completion time holds despite the failure.

## Results

Experiments (8 figures, 9 tables) report improved cluster resource utilization and user-request fulfillment, reduced cost, faster elastic scaling, and completion-time adherence under failures — the classic FinOps quartet (utilization, cost, responsiveness, reliability) treated jointly rather than one at a time.

## Relevance

For anyone operating Kubernetes/serverless platforms: the paper validates combining max-min fairness quota control with image-based scaling and lifetime floors, and it reframes SLAs around quota satisfaction — a design worth copying before inventing your own overselling policy.

## Related Notes

- [Straggler-Resilient Training via Elastic Trainable Subnetworks](../aimachinelearning/trainingoptimization/explanation-elastic-trainable-subnetworks-straggler-resilience.md)
- [KubeSentinel](../cloudinfrastructure/kubernetes/explanation-kubesentinel-resilience-validation.md)

## References

- Paper: https://arxiv.org/abs/2612.16813 (Yuhao Lin et al., Alibaba Cloud / CUHK-Shenzhen collaboration; 2026-12-10; 8 figures, 9 tables)
