---
title: Characterizing and Optimizing LLM Serving on Chiplet GPUs
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: Characterizing and Optimizing LLM Serving on Chiplet GPUs (arXiv:2612.39729)'
source_url: https://arxiv.org/abs/2612.39729
date: 2026-12-24
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# Characterizing and Optimizing LLM Serving on Chiplet GPUs

## Overview

This paper examines why LLM serving optimizations designed for monolithic GPUs behave unexpectedly on chiplet-based GPUs. Compute, memory, and I/O are physically distributed across dies, and interference can cross chiplet boundaries depending on transfer direction, concurrency, synchronization, and placement. The authors characterize these effects and build a chiplet-aware serving system on top of vLLM.

## Problem Statement

- Conventional serving systems overlook physically distributed compute, memory, and I/O resources.
- Performance anomalies appear during concurrent computation and communication, and interference spans chiplet boundaries.
- Existing solutions lack visibility into cross-chiplet interactions, overlook physical resource boundaries, or fail to isolate shared resources.

## Key Contribution

- Identifies four architectural root causes:
  - cross-die synchronization;
  - shared I/O contention;
  - physical link asymmetry;
  - insufficient die-level isolation.
- Proposes three design guidelines for chiplet-aware LLM serving.
- Implements a prototype on vLLM and evaluates disaggregated prefill-decode serving.

## Technical Approach

1. **Select resource-efficient transports** according to the physical datapaths.
2. **Coordinate execution** through hardware-aware queue placement and synchronization management.
3. **Respect physical resource boundaries** through topology-aware placement and die-level partitioning.
4. Evaluate disaggregated prefill-decode serving across four LLMs ranging from **30B to 671B parameters** on an **eight-GPU MI300X server**.

## Results

- The prototype achieves up to **5.08× the throughput** of colocated serving.
- It achieves up to **16.3× lower tail latency** than colocated serving.
- It eliminates the observed runtime crashes under tensor-parallel serving.

## Relevance to Our Domain

This is directly relevant to LLM serving infrastructure and distributed systems. It shows that hardware topology must be part of serving optimization, especially for disaggregated prefill-decode and tensor-parallel workloads on chiplet GPUs. The vLLM-based prototype offers a concrete direction for chiplet-aware placement, transport selection, and synchronization.

## References

- Paper: https://arxiv.org/abs/2612.39729
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.39729
