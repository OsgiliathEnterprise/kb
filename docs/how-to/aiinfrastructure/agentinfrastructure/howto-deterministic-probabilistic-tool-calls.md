---
title: 'Separating Deterministic and Probabilistic Tool Calls: Enforced Controls for
  Agentic Systems in Model-Risk-Regulated Environments'
diataxis: How-to Guide
domain: ai-infrastructure
topic: agent-infrastructure
source: arXiv (2612.45209)
source_url: https://arxiv.org/abs/2612.45209
date: '2026-12-29'
keywords:
- knowledge-base
- agent-infrastructure
- ai-infrastructure
- how-to
---
# Separating Deterministic and Probabilistic Tool Calls: Enforced Controls for Agentic Systems in Model-Risk-Regulated Environments

## Overview

This paper proposes an architecture for agent systems in regulated environments where deterministic work must be reproducible and validated. The model proposes a plan containing registered tool identifiers and references to trusted fields; code, rather than the model, checks the plan and executes approved, hash-pinned tools. Calls are divided into deterministic, external, and probabilistic classes, with probabilistic outputs carrying taint until a registered deterministic validator clears them.

## Problem Statement

When an LLM writes, selects, or executes code, a probabilistic component may perform work that regulated settings require to be reproducible. Instructions alone do not guarantee that forbidden changes are prevented. The proposed separation assigns enforcement to code and treats model output as untrusted until validated.

## Key Contribution

- Keeps regulated deterministic execution out of the model's direct control.
- Uses registered tool identifiers and trusted field references in a proposed plan.
- Executes approved tools with hash pinning after code checks.
- Classifies calls as deterministic, external, or probabilistic and propagates taint from probabilistic outputs.
- Requires a registered deterministic validator before tainted output can enter regulated arguments.

## Technical Approach and Procedure

1. Have the model propose a plan of registered tool identifiers and trusted field references.
2. Have code validate the plan before execution.
3. Run only approved, hash-pinned tools.
4. Mark probabilistic outputs as tainted and prevent them from entering regulated arguments automatically.
5. Require a registered deterministic validator to clear the taint before the regulated operation proceeds.

## Results

In an exploratory 60-episode task evaluation, the paper reports 17 of 20 episodes matching ground truth, compared with 20 of 20 for each of two baselines; all 17 decision records replayed without a model call. In a 128-episode change-control study, approved content or tests changed in 12 of 32 episodes with no control, 5 of 32 with instructions only, and 0 of 64 with enforcement. Across two model comparisons of 1,920 episodes each over twelve synthetic controls, instructions alone left 55 of 480 episodes with a forbidden change for two smaller models and 0 of 480 for two larger ones; enforcement blocked all 223 attempts. The authors emphasize that these are synthetic scenarios and do not establish superiority for every model.

## Relevance to Our Domain

This is a concrete runtime-enforcement pattern for agent infrastructure. It separates planning from execution and makes taint propagation part of the authorization boundary, which is relevant to regulated tool-using agents.

## References

- Paper: https://arxiv.org/abs/2612.45209
- DOI: https://doi.org/10.48550/arXiv.2612.45209
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.45209

## Grounding

Checked on 2026-12-29 against the arXiv abstract page and API record. This is an original synthesis based on the abstract; no full-text reproduction or independent result verification was attempted. Semantic Scholar returned HTTP 429, and targeted web_search and SearXNG queries returned no usable related-work results.
