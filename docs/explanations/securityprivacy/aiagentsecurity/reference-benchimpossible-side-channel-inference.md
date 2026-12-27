---
title: 'Big Agent is Watching You: An Empirical Study of Things That Should Probably
  Not Work'
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: arXiv
source_url: https://arxiv.org/abs/2612.39025
date: 2026-12-23
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# Big Agent is Watching You: An Empirical Study of Things That Should Probably Not Work

## Overview
BenchImpossible measures whether general-purpose coding agents can recover hidden information from incidental observations. Its 60 tasks cover five real-world settings, including physical measurements, logical traces, and residual content. The benchmark is useful as a privacy and security reference because a rejected or partially graded answer can still reveal sensitive information.

## Problem Statement
Side channels are traces collected for another purpose that nevertheless disclose an activity: electricity readings can reveal occupancy, and timing or traffic patterns can reveal otherwise hidden facts. A binary grader may award zero even when the submitted prediction contains substantial correct information.

## Key Contribution
- A taxonomy of tasks based on evidence channel and required capability, with executable graders independent of the agent’s method.
- A controlled evaluation of 15 agent configurations, three attempts per task, and 2,700 trials.
- Metrics that distinguish average passes across attempts, tasks solved at least once, and tasks solved on all three attempts.
- A manual audit of rejected submissions to measure information that the official score does not capture.

## Technical Approach
Each agent receives a fresh workspace containing the observations, reference examples when available, and one question. It has 900 seconds to inspect files, write and run code, and submit a JSON answer. Tasks include cue selection, signal extraction, reference matching, cross-condition transfer, and joint constraint solving. The paper also reports Avg@3, Pass@3, and Pass3 metrics.

## Results
- The leading configuration, GPT-6.3 Astra with Codex, reaches 77.2% Avg@3, solves 51 of 60 tasks at least once, and solves 43 on all three attempts.
- Across all configurations, 52 tasks are solved by at least one system; no system solves the remaining eight.
- Cue-selection trials average 60.2% passes versus 31.0% for signal extraction across the evaluated systems.
- In the occupancy audit, all seven inspected rejected diaries identified at least 46 of 48 hours correctly, illustrating why zero credit is not equivalent to no disclosure.

## Relevance to Our Domain
This note belongs to AI-agent security and privacy because it demonstrates that agent capability can amplify side-channel inference. It also supplies a benchmark design for measuring leakage beyond pass/fail scores.

## References
- Paper: https://arxiv.org/abs/2612.39025
- HTML: https://arxiv.org/html/2612.39025
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.39025?fields=title,citationCount,year (lookup unavailable during this run)
