---
title: EvolvingResearch — evaluating deep research agents under changing requirements
diataxis: Explanation
domain: ai-machine-learning
topic: llm-evaluation
source: arXiv
source_url: https://arxiv.org/abs/2612.41016
date: 2026-12-24
keywords:
- knowledge-base
- llm-evaluation
- ai-machine-learning
- explanations
---
# EvolvingResearch Benchmark: Adapting to Evolving User Requirements

## Overview
EvolvingResearch is a multi-turn benchmark for deep research agents. It tests whether an agent can adapt when a user deepens, withdraws, or changes requirements during a research task, rather than evaluating only a single report against fixed instructions. The benchmark contains 150 tasks with 543 annotated turns and was evaluated with five frontier models in a shared ReAct harness.

## Problem Statement
Most deep-research evaluations use one-turn tasks with stable requirements. That setup cannot reveal whether an agent preserves earlier instructions, responds to new ones, or respects the requested scope after the research direction changes.

## Key Contribution
- Builds 150 multi-turn tasks from DRACO tasks and their original rubrics.
- Covers four scenarios: deepening, requirement withdrawal, direction switching, and mixed changes.
- Uses a predefined user-query sequence shared across agents and turn-specific evaluation criteria.
- Evaluates three dimensions: satisfaction of continuing requirements, satisfaction of newly applicable requirements, and scope compliance.
- Provides turn-level analysis as well as final-report evaluation.

## Benchmark Reference
| Element | Specification |
| --- | --- |
| Tasks | 150 multi-turn research tasks |
| Annotated turns | 543 |
| Scenarios | Deepening, withdrawal, direction switching, mixed |
| Models | Five frontier models in a shared ReAct harness |
| Evaluation dimensions | Continuing requirements, new requirements, scope compliance |
| Artifacts | Benchmark and evaluation code at https://github.com/zjukg/EvolvingResearch |

## Results
Adaptation is incomplete and uneven. Model strengths vary by scenario and evaluation dimension, and scope compliance is a shared weakness, particularly when the research direction switches. Satisfaction of continuing requirements can decline as tasks change; previously satisfied requirements may become unmet when users return to them. These findings show why final-turn or single-turn scores alone are insufficient.

## Relevance to Our Domain
EvolvingResearch supplies a concrete evaluation protocol for long-horizon research agents. It is useful for designing tests that track requirement continuity, newly issued instructions, and scope compliance throughout a conversation rather than only at completion.

## Benchmark construction and scoring

- Four scenarios contain 29 tasks/72 turns, 39/94, 32/127, and 50/250 respectively; 150 tasks and 543 turns in total.
- All 407 candidate tasks were reviewed turn by turn by 13 professional annotators, with about 296 person-hours; 50 of the final 150 tasks were mixed-scenario tasks, each with five turns.
- Q, U, and P are reported on a 0–100 scale. The judge runs independently five times and uses majority verdicts; DeepSeek-V4-Pro-0813 is the reported judge. Overall is the equal-weight mean of the four scenario scores.
- The repository provides the shared ReAct harness, dataset, and evaluation details; the leaderboard is time-sensitive and should be checked at its URL before reuse.

## References
- Full text: https://arxiv.org/html/2612.41016v1
- Paper: https://arxiv.org/abs/2612.41016
- Benchmark and code: https://github.com/zjukg/EvolvingResearch
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.41016?fields=title,citationCount,year (citation count unavailable; HTTP 429)
