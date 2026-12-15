---
title: 'Plan Before You Deploy: Simulating KV-Cache Policies with TierSim'
diataxis: How-to Guide
domain: cloud-infrastructure
topic: llm-serving
source: arXiv
source_url: https://arxiv.org/abs/2612.22271
date: 2026-12-15
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- how-to
---
# Plan Before You Deploy: Simulating KV-Cache Policies with TierSim

## Overview
TierSim (the simulator introduced in "Plan Before You Deploy") lets you model how a KV-cache management policy — eviction, offloading to CPU/NVMe tiers, prefix reuse — will behave *before* committing it to a production LLM serving stack. Instead of the usual trial-and-error on live traffic, you describe your workload and memory hierarchy, replay it against candidate policies, and compare predicted cost/latency/hit-rate outcomes offline.

## Problem Statement
KV-cache tiering and eviction policies interact in non-obvious ways with workload mix (session lengths, burstiness, reuse patterns). Choosing them empirically on a production gateway is slow, risky, and expensive: a bad eviction policy silently degrades tail latency or forces recomputation storms. There was no lightweight way to compare policies up front.

## Steps
1. **Characterize the workload.** Capture or synthesize the request stream your serving layer sees: prompt lengths, session reuse patterns, arrival rate.
2. **Describe the memory hierarchy.** Declare the cache tiers you actually have (HBM, CPU RAM, NVMe) with their capacities and bandwidths, plus the candidate policies for each tier (LRU-style eviction, prefix-cache retention, offload triggers).
3. **Instantiate TierSim** with the workload + hierarchy + policy configuration from the paper's framework.
4. **Replay and compare.** Run the simulated workload against each candidate policy set; read off the metrics that matter to your SLA (cache hit rate, recomputation volume, latency, memory pressure).
5. **Pick the winner, then deploy.** Only after the offline comparison narrows the field, roll the best policy to staging — dramatically reducing the number of production experiments.

## Verification
A correct run reproduces the expected qualitative behaviour: policies with higher predicted hit rates should show lower simulated recompute volume for the same workload, and shrinking a tier's declared capacity should monotonically degrade its hit rate.

## Troubleshooting
- **Simulated hit rates disagree with production.** Re-check workload fidelity — tiered KV behaviour is extremely sensitive to session reuse statistics; a traffic trace from a different product will mislead the comparison.
- **Results unstable across runs.** Fix the random seeds of the workload generator and make sure tier bandwidth parameters match the real hardware profile.

## Relevance to Our Domain
This is the "measure twice, cut once" tool for the agent-infrastructure and LLM-serving work in this KB: any team layering CPU/NVMe KV offloading (see CODA) or learned eviction (see KV-Cheese) should simulate policy variants offline before touching a GPU cluster.

## References
- Paper: https://arxiv.org/abs/2612.22271
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.22271
