---
title: 'DeepSWE-Pro: Long-Horizon Tasks with Interdependent Requirements'
diataxis: Explanation
domain: software-engineering
topic: ai-assisted-dev
source: 'arXiv: DeepSWE-Pro: Long-Horizon Tasks with Interdependent Requirements (arXiv:2612.37611)'
source_url: https://arxiv.org/abs/2612.37611
date: '2026-12-26'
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

## Task and verifier protocol

Each task pairs a public specification and pinned repository snapshot with an offline containerized environment and fine-grained behavioral verifiers. The agent must submit a committed patch; uncommitted edits are excluded. Functional (F2P) and regression (P2P) checks can include both individual behavior checks and joint checks of shared constraints. Hidden tests and reference patches are inaccessible to the agent, and strict task success requires all applicable mandatory checks and build conditions to pass.

The characterization framework separates five difficulty dimensions—algorithmic reasoning, behavioral/state semantics, codebase understanding, integration coupling, and backward compatibility—from six structural measures: functional scope, dependency depth, shared-constraint breadth, dependency-chain coverage, within-chain constraint coverage, and dependency chaining.

## Evaluation protocol and results

The paper evaluates nine models with the same mini-SWE-agent scaffold, a maximum of 1,000 agent steps and three hours per task, with external network access disabled. Pass@1 ranges from 4.85% to 49.78%; at least one model resolves 165 of 227 tasks, while 62 remain unresolved across the observed runs. Mean per-task F2P scores (70.5%) are substantially higher than the 26.3% that pass the entire F2P suite, illustrating why partial completion and strict success should be reported separately.

## Limitations

The authors note subjective difficulty ratings and annotations, a single agent scaffold, one attempt per model–task pair, and no direct measurement of non-functional properties such as runtime, memory, or disk footprint. Task structure also does not directly measure human completion time.

## References

- [arXiv abstract — arXiv:2612.37611](https://arxiv.org/abs/2612.37611)
- [arXiv HTML full text](https://arxiv.org/html/2612.37611)
- [DOI: 10.48550/arXiv.2612.37611](https://doi.org/10.48550/arXiv.2612.37611)
- [DeepSWE — arXiv:2607.07946](https://arxiv.org/abs/2607.07946)
