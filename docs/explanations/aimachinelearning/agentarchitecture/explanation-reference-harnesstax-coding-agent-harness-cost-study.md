---
title: 'HarnessTax: How Much Does the Harness Matter for Coding Agents?'
diataxis: Explanation
domain: ai-machine-learning
topic: agent-architecture
source: 'arXiv: HarnessTax: How Much Does the Harness Matter for Coding Agents? (arXiv:2612.05657)'
source_url: https://arxiv.org/abs/2612.05657
date: 2026-12-04
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- explanations
---
# HarnessTax: How Much Does the Harness Matter for Coding Agents?

## Overview

The first systematic measurement of how production coding-agent **harnesses** (and their individual components) affect cost and success rate. Eight models are run in three production harnesses — Claude Code, Codex, and Pi — on four benchmarks (SWE-bench Lite, Terminal-Bench 2.0 and 4.0, Terminal-Bench Science 0.1), with single-component ablations to isolate what each design choice contributes.

## Problem Statement

Every coding agent is a model inside a harness (system prompt, tool definitions, context management, subagents, etc.), yet there was no principled measurement of what the harness adds, which components matter, and when it changes what a model can solve — versus simply making it more expensive.

## Key Findings (lookup table)

| Question | Finding |
|----------|---------|
| Harness effect on success rate (fixed model) | Little to none; gaps rarely statistically significant |
| Harness effect on cost (fixed model) | Large — the **"harness tax"** |
| Magnitude example | Claude Fable 5 on Terminal-Bench 4.0: Claude Code costs **2.1×** Pi at no detectable success-rate gap |
| Pareto frontier | **Pi, with only four tools**, is on the cost–success Pareto frontier on every benchmark |
| Cross-harness portability | Models perform competitively *outside* their provider's harness, often cheaper |
| Main cost driver | System prompt + tool definitions + accumulated context re-sent on every model call — **including definitions of tools the model never calls** |
| When success does differ | Partly system-level features (e.g., handling large image inputs) |
| Component ablation example | Enabling subagents in Codex: **+3.0× cost** on Terminal-Bench 2.0 with no success-rate improvement |

## Method Notes

- Design: fixed candidate pools, harness as the only variable; five harness components modified one at a time to isolate effects.
- Coverage: 8 models × 3 production harnesses × 4 benchmarks (SWE-bench Lite, Terminal-Bench 2.0, Terminal-Bench 4.0, Terminal-Bench Science 0.1).

## Relevance to Our Domain

A quantitative anchor for the KB's agent-harness thread (harness design studies, harness-as-runtime-policy notes): success rate is mostly model-determined, **cost is harness-determined**. Practical implications: (1) tool-definition bloat is a direct token cost on every call — prune unused tools; (2) subagents are a 3× cost option that needs per-task justification; (3) minimal-tool harnesses like Pi can match richer ones on cost–success, which reframes "harness depth" as an economic variable rather than a capability one.

## References

- Paper: https://arxiv.org/abs/2612.05657
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.05657
