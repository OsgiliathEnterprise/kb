---
title: 'UltraSim: Simulating Large-Scale AI Clusters at Packet Level on GPUs — GPU-Native
  Packet-Level Cluster Simulator'
diataxis: Explanation
domain: cloud-infrastructure
topic: distributed-systems
source: 'arXiv: UltraSim: Simulating Large-Scale AI Clusters at Packet Level on GPUs
  — GPU-Native (arXiv:2612.00096)'
source_url: https://arxiv.org/abs/2612.00096
date: 2026-12-02
keywords:
- knowledge-base
- distributed-systems
- cloud-infrastructure
- explanations
---
# UltraSim: Simulating Large-Scale AI Clusters at Packet Level on GPUs — GPU-Native Packet-Level Cluster Simulator

## Overview

UltraSim is a packet-level simulator for large-scale AI clusters that runs entirely on a single physical GPU as one persistent kernel. It targets the configuration-exploration problem in LLM deployment — sweeping parallelization, placement, and communication choices — where CPU-based simulators are far too slow (hours per training step across thousands of GPUs, weeks for a design sweep) and existing GPU simulators give up either causality or lossless transport semantics.

## Problem Statement

Efficiently deploying LLM workloads on large clusters requires exploring many configurations of parallelization, placement, and communication — impractical to do directly on production clusters. Packet-level simulation has the fidelity this exploration needs, but CPU-based simulators make design sweeps take weeks. GPU-accelerated simulators exist, but they trade off causality or lossless transport for speed, which undermines their use for real cluster design decisions.

## Key Contribution

- A packet-level AI-cluster simulator implemented as a single persistent kernel on one GPU — no distributed simulation runtime.
- The core enabling observation: the *flows* of an LLM workload and their *order* are known before the simulation starts; only their *timing* depends on the network. This separation lets UltraSim process packets from thousands of flows in parallel while still preserving causality and lossless transport.
- A demonstrated order-of-magnitude speedup over both CPU-based (ns-3, SimAI) baselines with accuracy within a fraction of a percent on key metrics.

## Technical Approach

The simulator exploits the structure of LLM workload communication: collectives such as all-to-all produce flows whose identities and sequence are deterministic given the job configuration. UltraSim precomputes flow structure, then executes packet timing in parallel across GPU threads inside one persistent kernel. Because event ordering is derived from the known flow order rather than reconstructed from global time, causality holds even though thousands of flows advance concurrently on the device.

## Results (reference figures)

| Metric | Result |
|--------|--------|
| 2,048-GPU DeepSeek V4-Pro training step | Simulated in ~3 hours on one physical GPU; SimAI does not finish it in two days |
| Throughput vs SimAI (LLM training) | Up to 109× faster |
| Throughput vs SimAI (LLM inference) | Up to 138× faster |
| Synchronous RL step, 8 GPUs | Within 4.7% of the real deployment |
| Single 4,096-GPU all-to-all vs ns-3 | 82× faster; round-trip and flow completion times within 0.1% |

Practical impact: AI cluster configuration exploration drops from weeks to hours.

## Relevance to Our Domain

For anyone planning or tuning GPU clusters (training farms, inference fleets), UltraSim offers a fast, high-fidelity what-if tool that sits between coarse analytical models and production dry-runs. It complements serving-level simulators (e.g., LEDGE for edge, InferaSim for configuration trials) by covering the network layer at packet granularity — useful when communication topology, congestion, or collective scheduling is the design variable.

## References

- Paper: https://arxiv.org/abs/2612.00096
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.00096
- Authors: Man-Kit Sit, Matej Sandor, Yi-Chieh Wang, Guangming Sheng, Nick Lau, Luo Mai (published 2026-11-30)
