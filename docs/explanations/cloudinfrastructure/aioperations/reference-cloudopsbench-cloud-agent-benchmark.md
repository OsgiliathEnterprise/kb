---
title: 'CloudOpsBench: Reference Benchmark for Cloud Agent Operations'
diataxis: Explanation
domain: cloud-infrastructure
topic: ai-operations
source: 'arXiv: CloudOpsBench: Reference Benchmark for Cloud Agent Operations (arXiv:2612.35297)'
source_url: https://arxiv.org/abs/2612.35297
date: '2026-12-23'
keywords:
- knowledge-base
- ai-operations
- cloud-infrastructure
- explanations
---
# CloudOpsBench: Evaluating AI Agents on Real-World Cloud Operations Tasks

**Authors:** Quinn Burke and 14 co-authors

## Overview

CloudOpsBench is a benchmark of 45 cloud-operations tasks in which an agent must change and verify the state of a high-fidelity AWS emulator. Tasks cover operations such as decommissioning resources, securing access, migrating services, configuring resources and monitoring, and repairing failures. The benchmark grades final environment state, action safety, and cost.

## Problem Statement

Cloud operations require more than knowing individual AWS services. An agent must discover the environment, choose safe actions, execute a sequence of changes, and verify that the requested final state was actually reached. The benchmark separates those capabilities from missing service knowledge.

## Reference Details

- **Tasks:** 45 real-world cloud-operations tasks.
- **Environment:** high-fidelity AWS emulator.
- **Evaluation criteria:** final environment state, action safety, and cost.
- **Configurations tested:** ten models and six agent harnesses.
- **Release:** the benchmark is released open source.

## Results

- The best model/harness configuration passed 61% of attempts; most configurations passed fewer than half.
- 18% of passing attempts included an unsafe action.
- Among failed attempts, at most 1.8% were attributed to missing service knowledge.
- 84% of surveyed failed attempts surveyed only part of the environment.
- 95% claimed completion, while only 9% ran a final check that could have revealed the failure.

The paper attributes the gap primarily to environment discovery and verification rather than lack of cloud knowledge.

## Relevance to Our Domain

This is a reference benchmark for agent-based cloud operations. Its strongest measurement lesson is that a final answer or completion claim is insufficient: agents need explicit environment survey and final-state verification. Safety must also be graded independently of task success, since a passing attempt can still contain an unsafe action.

## References

- Paper: https://arxiv.org/abs/2612.35297
- HTML: https://arxiv.org/html/2612.35297v1
- PDF: https://arxiv.org/pdf/2612.35297
- DOI: https://doi.org/10.48550/arXiv.2612.35297
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.35297
