---
title: 'Pegasus: Probabilistic Performance Guarantees for On-Demand Provisioning of
  Service Compositions'
diataxis: Explanation
domain: cloud-infrastructure
topic: distributed-systems
source: 'arXiv: Pegasus: Probabilistic Performance Guarantees for On-Demand Provisioning
  of (arXiv:2612.06197)'
source_url: https://arxiv.org/abs/2612.06197
date: 2026-12-05
keywords:
- knowledge-base
- distributed-systems
- cloud-infrastructure
- explanations
---
# Pegasus: Probabilistic Performance Guarantees for On-Demand Provisioning of Service Compositions

## Overview

Service providers increasingly need to promise probabilistic performance bounds — "the probability that tail latency stays below X is at least Y" — before they have deployed anything. Classically that means benchmarking every configuration empirically, which becomes impossible in agentic environments where services are generated, composed, and configured on demand: the configuration space is simply too vast to measure. Pegasus (Sedlak, Gravara, Casamayor-Pujol, Nastic, Dustdar — TU Graz / IBM Research) shows that end-to-end performance bounds for a service composition can be derived from *isolated* per-service benchmarks alone, using Gaussian processes plus conservative queuing analysis composed in closed form.

## Problem Statement

Two pressures collide: (1) customers and SLAs demand quantitative tail-latency guarantees, and (2) the only established way to produce them — extensive benchmarking across configurations — requires deploying entire applications at scale. In on-demand/agentic service composition, where each deployment is a novel combination of generated services, empirical benchmarking does not scale at all. Providers either over-provision defensively or cannot answer the guarantee question before deployment.

## Key Contribution

- **Isolated-benchmark-only guarantees**: end-to-end performance bounds for a composition derived without ever running the composed system.
- **Gaussian-process execution-time models** per service, with conservative queuing bounds extracted explicitly according to the amount of missing evidence (i.e., the bound degrades gracefully as benchmark data shrinks).
- **Closed-form composition** of services with the arrival process at cost linear in the number of services — bounding a 63-service application takes roughly 10 seconds.

## Technical Approach

Pegasus treats each service independently: a GP learns its execution-time distribution from ~50 benchmark runs, and a queuing-theoretic bound is derived that conservatively accounts for how much evidence is missing (fewer data points → wider bound). The per-service bounds are then composed with the arrival process in closed form rather than by simulation, so the end-to-end tail-latency probability scales linearly with the number of services. The design point is conservatism: the guarantee must *hold*, not merely be tight, which is why missing evidence widens the bound instead of being ignored.

## Results

- Evaluated on **15 service compositions** of 3–6 services spanning audio, lidar, and vision applications.
- Pegasus's bounds **hold on every composition at a median of 1.97× the measured P95 latency**, whereas baselines either fail to hold or only hold at 4.9× — i.e., roughly 2.5× tighter while remaining valid.
- ~**50 benchmark runs per service** suffice for a reliable guarantee; a **63-service application is bounded in ~10 s**.

## Relevance to Our Domain

This is directly applicable to the agentic-workload provisioning problem that keeps appearing in our LLM-serving and distributed-systems notes: when pipelines (or agents) compose services on demand, "deploy then benchmark" is too late. The GP-plus-conservative-queuing pattern — model each component, propagate uncertainty in closed form, pay for missing evidence with bound width — is a reusable recipe for capacity planning anywhere end-to-end guarantees matter but the combinatorial space of compositions is unmeasurable.

## References

- Paper: https://arxiv.org/abs/2612.06197
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.06197
- Related KB notes: `cloud-infrastructure/distributed-systems/` topic series (SLO-aware scheduling, load balancing)
