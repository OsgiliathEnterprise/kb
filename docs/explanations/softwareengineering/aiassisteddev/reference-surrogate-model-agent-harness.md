---
title: A harness for evaluating coding agents that build surrogate models
diataxis: Explanation
domain: software-engineering
topic: ai-assisted-dev
source: arXiv (2612.39727)
source_url: https://arxiv.org/abs/2612.39727
date: 2026-12-23
keywords:
- knowledge-base
- ai-assisted-dev
- software-engineering
- explanations
---
# A harness for evaluating coding agents that build surrogate models

## Overview
This paper defines a fixed evaluation harness for coding agents that construct machine-learning surrogate models. It is particularly relevant to scientific computing, where optimization and uncertainty quantification may require many expensive forward solves.

## Problem Statement
Agent evaluation must prevent unfair behavior such as reading the grader, reusing earlier work, or scoring on data chosen by the agent. A fair harness needs to specify what remains frozen and what tooling is allowed to change.

## Key Contribution
- A harness defined mathematically using the category-theoretic formalism **Harn**.
- Frozen task, time limit, session isolation, and grading on a test set the agent never sees.
- Only the tooling supplied to the agent is allowed to vary.
- Ten surrogate problems ranging from tabular datasets to PDE solves, with three tooling levels and repeated runs for reliability estimates.

## Technical Approach
The harness separates the fixed evaluation environment from the agent's tooling. Bare coding agents, agents guided by surrogate-modeling skills, and planning agents with planning tools are compared under the same frozen conditions.

## Results
- Each of ten problems was run ten times at each of three tooling levels, giving 300 sessions.
- Agents delivered a passing surrogate model in **283 of 300 sessions**.
- The authors conclude that coding agents can take over much of the model-building portion of a scientific ML expert's role for the problems tested, while the harness is designed to make that conclusion auditable.

## Relevance to Our Domain
This is a useful reference for AI-assisted scientific software engineering and for evaluating agents on surrogate modeling, including PDE-related workflows. The frozen hidden test set and session isolation are important safeguards against evaluation contamination.

## References
- Paper: https://arxiv.org/abs/2612.39727
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.39727?fields=title,citationCount,year (citationCount=0 at lookup)
