---
title: 'DeepSWE-Pro: Long-Horizon Tasks with Interdependent Requirements'
diataxis: Explanation
domain: software-engineering
topic: ai-assisted-dev
source: 'arXiv: DeepSWE-Pro: Long-Horizon Tasks with Interdependent Requirements (arXiv:2612.37611)'
source_url: https://arxiv.org/abs/2612.37611
date: '2026-12-23'
keywords:
- knowledge-base
- ai-assisted-dev
- software-engineering
- explanations
---
# DeepSWE-Pro — Interdependent Requirements

## Overview

DeepSWE-Pro extends DeepSWE with long-horizon, repository-level software-engineering tasks centered on interdependent requirements. It contains 227 original tasks across 94 repositories and 22 programming languages. The benchmark is designed to distinguish completion of individual functional behaviors from satisfaction of shared constraints.

## Benchmark construction

The authors use an iterative pipeline combining automated generation, human review, and execution-based validation. Each task includes an original specification with clarifying context, a purpose-built execution environment, and fine-grained behavioral verifiers. Tasks are characterized using five dimensions of engineering difficulty and six structural metrics covering functional scope, dependency structure, and shared constraints.

## Comparison with DeepSWE

The abstract reports broader functional scope (8.95 versus 6.98 units) and greater dependency depth (5.17 versus 2.98 units). Among tasks with 7–10 functional units, after standardizing for scope, DeepSWE-Pro has a higher proportion rated at the highest difficulty level on each of the five dimensions and greater mean coverage by dependency chains of at least four units (73.07% versus 17.01%).

## Agent evaluation

Under a unified agent scaffold, the highest pass@1 among nine frontier models is 49.78%. At comparable scope, all nine models have lower resolution rates on tasks with high algorithmic reasoning demands, but resolution rates do not consistently decline with dependency depth. Verification outcomes and trajectories show patches that pass checks for individual behaviors while violating shared constraints when those behaviors interact.

## Reproducibility and limits

The benchmark, verifiers, and container images are released for reproducible evaluation. The abstract reports benchmark results rather than a universal measure of coding-agent quality; dependency depth and functional scope must be considered together.

## References

- https://arxiv.org/abs/2612.37611
