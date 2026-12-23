---
title: 'AgentENV: Stateful Sandbox Scaling for Long-Horizon Agents'
diataxis: Explanation
domain: ai-infrastructure
topic: agent-infrastructure
source: 'arXiv: AgentENV: Stateful Sandbox Scaling for Long-Horizon Agents (arXiv:2612.35218)'
source_url: https://arxiv.org/abs/2612.35218
date: '2026-12-23'
keywords:
- knowledge-base
- agent-infrastructure
- ai-infrastructure
- explanations
---
# AgentENV — Stateful Sandbox Scaling through State Elasticity

## Overview

AgentENV is a microVM-based sandbox platform for AI agents whose workflows continually modify files, processes, and other environment state. Its main idea is **state elasticity**: decouple the logical environment state from the physical resources used to execute it.

## Problem Statement

Agent environments persist across operations with widely varying resource demands. Conventional serverless platforms either retain underutilized resources or pay for costly state transitions. Production characterization at Moonshot AI, covering tens of millions of rollouts, found that environment state evolves incrementally, is accessed sparsely, and persists long after active execution.

## Key Contributions

- A unified incremental representation of disk and memory state.
- Checkpoints preserve only modified state rather than complete images.
- Sandboxes can start and execute without downloading entire disk and memory images upfront.
- Physical resource allocation adapts to workload demand.
- MicroVM isolation is retained while enabling high-density sandbox hosting.

## Technical Approach

AgentENV represents disk and memory changes incrementally. This allows fast checkpointing and restoration, lazy use of state, and dynamic allocation of physical resources. The same representation supports concurrent snapshotting, remote restoration, and subsequent execution.

## Results

- Concurrent snapshotting is accelerated by up to 14.3×.
- Remote restoration and subsequent execution are accelerated by up to 9.16×.
- Real agent trajectories show 8.2–42.0× higher peak rollout throughput under a fixed memory budget; throughput matches Docker while providing microVM isolation.
- In production at Moonshot AI, sandbox startup is sub-second and memory overcommit exceeds 6×, serving tens of millions of rollouts for Kimi K3 and K3.1 training.

## Relevance to Our Domain

Directly relevant to agent infrastructure and cloud execution environments. It provides concrete mechanisms for stateful sandbox checkpoints, restoration, resource adaptation, and dense hosting.

## References

- Paper: https://arxiv.org/abs/2612.35218
- DOI: https://doi.org/10.48550/arXiv.2612.35218
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.35218
