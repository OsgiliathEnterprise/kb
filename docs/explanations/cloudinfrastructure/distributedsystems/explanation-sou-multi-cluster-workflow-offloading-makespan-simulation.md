---
title: Offloading Scientific Workflow Jobs Across Multi-Cluster Environments via Prediction-Based
  Makespan Simulation
diataxis: Explanation
domain: cloud-infrastructure
topic: distributed-systems
source: 'arXiv: Offloading Scientific Workflow Jobs Across Multi-Cluster Environments
  via Prediction-Based (arXiv:2612.05917)'
source_url: https://arxiv.org/abs/2612.05917
date: 2026-12-05
keywords:
- knowledge-base
- distributed-systems
- cloud-infrastructure
- explanations
---
# Offloading Scientific Workflow Jobs Across Multi-Cluster Environments via Prediction-Based Makespan Simulation

## Overview

Scientific workflows routinely outgrow a single compute cluster, and researchers care about turnaround time as much as cost. This paper (Fomin, Bader, Schaeffer, Sherifi, Kao) proposes an *a priori* offloading heuristic: before the workflow runs, predict where each job should go by combining a learned runtime model with a makespan simulation, so the run meets a user-defined "time-to-result" deadline at minimum cost. Implemented as **SOU**, an extension of the Snakemake workflow manager, it simulates cross-cluster makespan with 5.9% average error and delivers workflows inside their time constraints at **40.6% lower cost** than naive offloading on two real bioinformatics workloads.

## Problem Statement

When a workflow exceeds one cluster's capacity, jobs can be offloaded to additional clusters — but the placement decision is made *before* execution, when actual runtimes are unknown. Naive strategies (offload by data size, round-robin) either miss deadlines or overpay for remote compute. The core difficulty: makespan depends on the joint schedule across heterogeneous clusters with different speeds and costs, and it must be predicted without running anything.

## Key Contribution

- **A two-step prediction-based offloading heuristic** that runs prior to execution:
  1. A regression model trained on historical executions predicts per-job runtimes.
  2. A workflow simulation iteratively offloads jobs — ordered by runtime or input data size — until the predicted makespan meets the user's time-to-result target.
- **SOU implementation**: the heuristic integrated into Snakemake, so existing workflow definitions gain multi-cluster placement with no rewrite.
- **Real-world evaluation** on two bioinformatics workflows with quantified simulation accuracy.

## Technical Approach

The design separates the two hard prediction problems. Runtime prediction is a supervised regression over historical job executions (features from the job description/environment). Makespan prediction is then a *simulation* rather than another model: given predicted runtimes and cluster capacities/costs, SOU iteratively moves jobs to remote clusters — prioritizing by runtime or input size (data gravity) — and re-simulates until the makespan constraint is satisfied. The simulation-based loop is what makes the approach robust: it respects workflow dependencies (DAG structure) rather than treating jobs independently, and the offloading decision is directly tied to the user's actual objective (a deadline), not a proxy metric.

## Results

- **Average makespan simulation error of 5.9%** across clusters — accurate enough that predicted deadlines hold in practice.
- Workflows **meet their time constraints in almost every case** at **40.6% lower cost than naive offloading**.
- Evaluated on two real-world bioinformatics workflows, demonstrating the approach outside synthetic benchmarks.

## Relevance to Our Domain

A clean reference for deadline-driven scheduling in heterogeneous multi-cluster environments — the same shape of problem as multi-region inference placement or HPC burst allocation. The transferable pattern: **predict runtimes cheaply, then decide placement by simulating the DAG against a user-stated objective (deadline + cost)** instead of optimizing an abstract proxy. Coupling with Snakemake also shows how to land such a scheduler in real scientific pipelines without forking the ecosystem.

## References

- Paper: https://arxiv.org/abs/2612.05917
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.05917
- Related KB notes: `cloud-infrastructure/distributed-systems/` topic series (load balancing, checkpoint-coordinated scheduling)
