---
title: FoamRSI — Dual-Level Harness Evolution for Agentic CFD in OpenFOAM
diataxis: Explanation
domain: ai-machine-learning
topic: self-improving-models
source: 'arXiv: FoamRSI — Dual-Level Harness Evolution for Agentic CFD in OpenFOAM
  (arXiv:2612.23954)'
source_url: https://arxiv.org/abs/2612.23954
date: 2026-12-16
keywords:
- knowledge-base
- self-improving-models
- ai-machine-learning
- explanations
---
# FoamRSI — Dual-Level Harness Evolution for Agentic CFD in OpenFOAM

## Overview
FoamRSI is a Recursive Self-Improving (RSI) agent for computational fluid dynamics: it drives OpenFOAM through an *adaptive harness* that the agent itself improves along two axes — the case-setup skill library and the harness code that executes and validates simulations. The pilot problem is dam-break bore propagation, a free-surface shallow-water scenario — squarely in the user's compressible/shallow-water simulation wheelhouse, but framed as an agent-systems contribution.

## Problem Statement
OpenFOAM has a steep expert barrier: case construction (dictionaries, mesh, boundary conditions) requires years of CFD tacit knowledge. Existing "agentic CFD" work hard-codes the solver, case-setup, and post-processing workflows, so agents can only execute inside a frozen procedure — they cannot adapt the procedure itself when physics demands it.

## Key Contribution
- **Dual-level RSI**: the agent evolves (1) a growing skill library for case setup and (2) the harness that orchestrates OpenFOAM runs, including validation logic — self-improvement at both the knowledge and the execution-scaffold levels.
- **Physics-grounded acceptance**: progress is gated by numerical validation against a dam-break bore propagation benchmark (shallow-water free-surface flow), not by LLM self-assessment.
- **Specialization**: first RSI agent scoped to CFD, contrasting with earlier self-improving work specialized to other domains (e.g., EvoX in deep-learning research).

## Technical Approach
The agent proposes case-setup changes and harness changes; each candidate run must pass numerical validation against the reference bore solution before being retained, making the improvement loop selection-pressure-driven by physics. This mirrors our harness-evolution literature (Meta-Harness, Extreme Harness Evolution, Meta-Harness Survey) but adds a hard scientific-computing verifier where code benchmarks usually provide the signal.

## Results
Proof-of-concept on dam-break bore propagation: the agent constructs and executes valid OpenFOAM free-surface simulations while improving its own skills and harness. As a pilot, it establishes the pattern rather than broad CFD coverage.

## Relevance to Our Domain
Two intersections. First, it extends our self-improving-models and harness-evolution coverage into scientific computing: the verifier is a PDE benchmark, the strictest acceptance signal we have seen in the harness-evolution line. Second, it connects to the user's own compressible-flow tooling interests (Euler solvers, NSCBC boundaries): an RSI harness that respects numerical validation is the credible way to put coding agents on CFD workloads — the physics gate is exactly the "functional tests are necessary but not sufficient" lesson from SWE-Gate, expressed in a scientific setting.

## References
- Paper: https://arxiv.org/abs/2612.23954
- Related: EvoX (deep-learning-research RSI) https://arxiv.org/abs/2612.03907
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.23954
