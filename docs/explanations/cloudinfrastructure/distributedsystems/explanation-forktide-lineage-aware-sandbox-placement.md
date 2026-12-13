---
title: 'ForkTide: Lineage-Aware Placement for Branching Code-Agent Sandboxes'
diataxis: Explanation
domain: cloud-infrastructure
topic: distributed-systems
source: 'arXiv: ForkTide: Lineage-Aware Placement for Branching Code-Agent Sandboxes
  (arXiv:2612.01191)'
source_url: https://arxiv.org/abs/2612.01191
date: 2026-12-02
keywords:
- knowledge-base
- distributed-systems
- cloud-infrastructure
- explanations
---
# ForkTide: Lineage-Aware Placement for Branching Code-Agent Sandboxes

## Overview

Parallel code-agent exploration (branching, parallel attempts, self-healing loops) spawns sibling sandboxes that share workspace ancestry and frequently issue expensive build/test/patch operations together. ForkTide is a placement system that resolves the core tension of this workload: co-locating siblings preserves parent state and avoids remote copies but funnels concurrent compilation, linking, and restores onto one host's execution slots and storage queue; distributing siblings relieves contention at the risk of redundant parent transfers.

## Problem Statement

Code-agent sandbox fleets need both **lineage locality** (siblings share a forked workspace) and **contention spreading** (concurrent builds saturate single-host CPU/storage). Naive fixed-spreading or affinity-based placement leaves part of this trade-off on the table; ForkTide makes placement decisions across consecutive stages with an explicit cost model.

## Key Contribution

- An **application-boundary incremental restore runtime**: a persistent per-host fork broker reconstructs immutable ancestor mappings so that evicted and later restored branches retain *physical page sharing* across sibling lifetimes.
- A **contention-aware multi-stage placement planner** that prices, per stage: lineage residency, empirically calibrated tool-width interference (how much concurrent build/test work degrades each other), and one-time remote parent transfers.
- An optional **receiving-side reservation** that protects reactive cross-host moves when local demand races an in-flight transfer.

## Results (Reference Numbers)

- **Native Linux calibration (4,320 restores)**: eight restored siblings mapping 128 MiB of tracked state landed on just **44 MiB of distinct physical pages**; cold batch readiness of **15.03–27.73 ms**.
- **Evaluation**: 40 GoogleTest/Python/Git tasks on two cloud VMs with a 72 MiB per-host snapshot budget, under both recorded timing and live GPU inference (3,409 verified SSE tool releases). ForkTide advances the latency–transfer Pareto frontier.
- vs fixed spreading: device writes + VPC snapshot bytes reduced by **9.6%** (recorded) / **10.3%** (live GPU, 95% CI [−310, −232] MiB); P95 point estimates 5.27 s vs 6.16 s (recorded), 6.73 s vs 7.50 s (live).
- vs ancestor-aware LRU and a shared-affinity placement ablation: **P95 latency reduced 36.5–45.5%** for only 7.6–9.5% additional bytes.

## Relevance to Our Domain

As coding agents increasingly explore in parallel branches (parallel PR attempts, speculative fixes), the sandbox fleet becomes a distributed-systems placement problem with copy-on-write lineage. ForkTide's cost model — residency + calibrated interference + one-time transfer pricing — is a reusable pattern for anyone orchestrating agent sandboxes on shared cloud VMs, and pairs with our notes on low-latency code sandboxes (Readie) and sandbox isolation (Metal Sandbox).

## References

- Paper: https://arxiv.org/abs/2612.01191
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.01191
