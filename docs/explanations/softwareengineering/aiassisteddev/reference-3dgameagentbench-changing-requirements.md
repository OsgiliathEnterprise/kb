---
title: '3DGameAgentBench: Evaluating Coding Agents under Changing Game Requirements'
diataxis: Explanation
domain: software-engineering
topic: ai-assisted-dev
source: arXiv
source_url: https://arxiv.org/abs/2612.41291
date: 2026-12-24
keywords:
- knowledge-base
- ai-assisted-dev
- software-engineering
- explanations
---
# 3DGameAgentBench — Evaluating Coding Agents under Changing Game Requirements

## Overview
3DGameAgentBench evaluates coding agents on browser-based 3D games whose requirements change over a dialogue. It follows saved builds and derives the expected tests from the full request history, rather than treating the final request as the only source of truth.

## Problem Statement
Testing only the latest request can miss damage to features required by earlier turns. Replaying every earlier test indiscriminately can also penalize a legitimate change requested later. A meaningful evaluation must distinguish requirements that remain active from requirements that were revised or withdrawn.

## Key Contribution
- A benchmark of 65 browser-based 3D games and 529 user requests.
- For every saved build, the request history determines which behaviors are tested and what those tests should expect.
- Delivered games are ranked, while selected tests are replayed across builds to locate failure onset and check whether requested changes persist.
- Earlier-turn and final-turn test suites provide complementary views of correctness.

## Technical Approach
The evaluation reconstructs the active requirement set at each saved build. It runs final-turn tests on the delivered game and earlier-turn tests on relevant saved versions. Replay across builds shows when a failure first appears and whether a later rule change remains effective through delivery.

## Results
- Among 25 agent configurations, the top two changed positions when tests for earlier requirements still in force were added.
- The study evaluated 1,525 builds with both test suites. Of 53 builds that passed every final-turn test, 25 failed at least one earlier-requirement test.
- In a separate study of 19 rule changes, 72 of 76 runs satisfied the new rule when it took effect, and all 72 continued to satisfy it at subsequent checks through delivery.

## Relevance to Our Domain
This belongs to AI-assisted development evaluation because it shows why final-patch or final-turn success is insufficient for interactive coding agents. History-aware test selection is needed to measure regression persistence without treating requested changes as regressions.

## References
- Paper: https://arxiv.org/abs/2612.41291
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.41291?fields=title,citationCount,year (citationCount 0 at check)
- Project page: https://3dgameagentbench.github.io/
