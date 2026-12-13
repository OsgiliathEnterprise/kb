---
title: 'Repo2Reproduce: An Agentic System Guided by Skills and Tools for Reproducing
  ML Research on AMD ROCm'
diataxis: How-to Guide
domain: ai-machine-learning
topic: ml-reproducibility
source: 'arXiv: Repo2Reproduce: An Agentic System Guided by Skills and Tools for Reproducing
  (arXiv:2612.07445)'
source_url: https://arxiv.org/abs/2612.07445
date: 2026-12-04
keywords:
- knowledge-base
- ml-reproducibility
- ai-machine-learning
- how-to
---
# Repo2Reproduce: An Agentic System Guided by Skills and Tools for Reproducing ML Research on AMD ROCm

## Goal

Reproduce a published ML paper's results from its public codebase — including porting CUDA code to AMD ROCm — using an **agentic system guided by purpose-built skills and tools**, instead of a general-purpose coding agent left unconstrained. Built by AMD and piloted by internal engineering teams.

## Why Unconstrained Agents Fail at This

AMD observed three consistent failure modes when general coding agents attempt scientific reproduction:

1. **Skipping or reordering reproduction stages** (e.g. running before environment setup is validated).
2. **Choosing repository defaults over the authors' configurations** — the paper's real settings live outside the repo's default config files.
3. **Functionally correct kernel rewrites that run far slower than the paper reports** — the port "works" but underperforms, silently invalidating the reproduction.

## Procedure

Repo2Reproduce structures the task into a staged workflow, where each stage is driven by a dedicated skill plus shared tooling:

1. **Analyze the repository** — use the repo-analysis tool to map entry points, configs, and dependencies before touching anything.
2. **Restore the authors' scientific configuration** (scientific configuration restoration skill) — recover hyperparameters and settings from the *paper*, not the repo defaults; this directly counters failure mode 2.
3. **Execute the reproduction in a controlled environment** (execution-repair skill + controlled experiment execution tools) — run, detect failures, and repair the environment iteratively rather than reordering or skipping stages; this counters failure mode 1.
4. **Verify outcomes against the paper's claimed results** (outcome verification skill) — compare metrics to the published numbers; do not accept "runs without crashing" as success.
5. **Port to the target platform when needed** — CUDA-to-ROCm porting handled by the **GEAK kernel optimization agent**, addressing failure mode 3 (correct-but-slow ports) by explicitly optimizing kernels.

## Evidence

- **Repo2ReproduceBench**: a benchmark of **25 reproduction tasks** curated from papers published at top-tier AI conferences.
- Measured as match against the authors' claimed results, the system raises the match rate of a state-of-the-art general-purpose coding agent from **52 % to 84 %**.
- The codebase is released publicly.

## Notes

- The stage-discipline idea transfers to any reproduction pipeline: make stages (analyze → configure-from-paper → execute-repair → verify) explicit skills that the agent must traverse, and add a kernel/performance optimization step whenever porting across hardware platforms.
- "Functionally correct but slower than the paper" is the most dangerous silent failure — outcome verification must compare *performance*, not just correctness.

## References

- Paper: https://arxiv.org/abs/2612.07445
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.07445?fields=title,citationCount,year
