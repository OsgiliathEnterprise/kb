---
title: Evaluating Code Slop in Long-Horizon Coding Agents
diataxis: Explanation
domain: developer-tools-practices
topic: ai-coding-agents
source: 'arXiv: Evaluating Code Slop in Long-Horizon Coding Agents (arXiv:2612.01914)'
source_url: https://arxiv.org/abs/2612.01914
date: 2026-12-02
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- explanations
---
# Evaluating Code Slop in Long-Horizon Coding Agents

**Authors:** Shubham Gandhi, Shyam Agarwal, Nachiket Kotalwar, Atharva Naik (cs.SE, cs.AI; submitted 2026-12-01)

## Overview

Coding-agent evaluations measure whether the agent *solves* the task and ignore the code it leaves behind for humans to review and maintain. This paper defines **code slop** — unnecessary code volume, control-flow complexity, and maintainability debt beyond what the task required — operationalizes it as trajectory-induced changes in three static-analysis metrics, and measures it across a 2,268-run evaluation to compare cleanup strategies.

## Problem Statement

- Task-success metrics are blind to review cost: an agent that passes tests while leaving a 3× codebase is "successful" by current evals.
- No standard way to quantify the *delta* in maintainability an agent's trajectory induces, let alone compare mitigation strategies against it.

## Method (lookup)

| Item | Value |
|---|---|
| Definition of code slop | Unnecessary volume + control-flow complexity + maintainability debt beyond task requirements |
| Operationalization | Trajectory-induced change in 3 static-analysis metrics (volume, complexity, debt) |
| Scale | 2,268 runs |
| Tasks | 42 SWE-EVO tasks |
| Models | 3 coding models × 3 seeds |
| Cleanup settings | 6 (including none, final-only, periodic schedules, monitor-triggered) |

## Results (lookup table)

| Finding | Value |
|---|---|
| Aggregate functional utility across policies | narrow band, 70–76% |
| Code-volume deltas across policies | −14.3 to −79.3 |
| Single final cleanup pass | barely reduces slop |
| Periodic in-trajectory cleanup | reduces slop; costly; requires a fixed cadence |
| Monitor-triggered cleanup policy | **largest reduction on all three slop metrics**; ~25% cheaper than the strongest periodic schedule |
| Robustness | reduction holds across most runs, not driven by outliers |
| Model interaction | largest gains for weaker models; strongest model already writes compact code and changes little |

## Key Takeaway

Coding agents should be evaluated on **maintainability of their work**, not only on task completion. The monitor-triggered cleanup policy is the actionable result: watch static-analysis signals during the trajectory and trigger cleanup when they cross thresholds, instead of paying for a fixed-cadence or end-of-run pass.

## Relevance to Our Domain

Directly extends the AI-slop line of work in this topic (the OSS pull-request study measured slop *in the wild*; this paper measures it *under controlled trajectories* and tests fixes). The three-metric operationalization is a ready-made recipe for adding a maintainability dimension to any internal coding-agent eval, and the monitor-triggered policy suggests where agentic cleanup tooling should invest.

## References

- Paper: https://arxiv.org/abs/2612.01914 (submitted 2026-12-01, cs.SE/cs.AI)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.01914?fields=citationCount,year
- Related: [[explanation-ai-slop-pull-requests-oss-study]] — slop measured in real OSS pull requests
