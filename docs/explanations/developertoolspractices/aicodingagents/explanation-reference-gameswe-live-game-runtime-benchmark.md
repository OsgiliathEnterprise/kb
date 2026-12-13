---
title: 'GameSWE: Evaluating Coding Agents in Live Game Runtimes'
diataxis: Explanation
domain: developer-tools-practices
topic: ai-coding-agents
source: 'arXiv: GameSWE: Evaluating Coding Agents in Live Game Runtimes (arXiv:2611.39516)'
source_url: https://arxiv.org/abs/2611.39516
date: 2026-12-01
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- explanations
---
# GameSWE: Evaluating Coding Agents in Live Game Runtimes

## Overview
GameSWE is a benchmark of **150 repair and construction tasks** built from open-source mods for **12 popular games across five programming languages**. Unlike repository-level benchmarks where a change is judged by the repo's own tests, every submission here is compiled, loaded into the *real game or its dedicated server* together with the pinned third-party mods it depends on, and judged by fail-to-pass and pass-to-pass tests executed in the live runtime — no mocks, no LLM judges.

## Problem Statement
Coding agents are increasingly evaluated on repository-level tasks where correctness is judged by the repository's own tests. But much real software runs *inside a live host program*, where correctness depends on runtime state, lifecycle events, and third-party components loaded alongside it. Repository-test benchmarks systematically miss this class of failure.

## Key Contribution
- A reproducible testbed whose code "must work where it runs": tasks are drawn from real game mod ecosystems (12 games, 5 languages), with pinned host versions and dependency mods so results are reproducible.
- Judgment by **fail-to-pass and pass-to-pass tests in the live runtime** — deterministic, no LLM judges, no mocks.
- A failure analysis of where agents break against a live host.

## Technical Approach
For each task: the agent receives the mod's code plus its dependency context; its submission is compiled and loaded into the actual game (or dedicated server) with the pinned third-party mods; the harness runs fail-to-pass tests (the bug must be fixed) and pass-to-pass tests (nothing else may break) inside that live environment. This makes host-convention violations — interfaces the ecosystem doesn't provide, lifecycle wiring, third-party API behavior — visible as test failures instead of being smoothed over by mocks or judge leniency.

## Results
Across **seven frontier and open-weight models**:
- The best agent resolves **69.0%** of tasks; three models remain at or below **25.0%**.
- Even the best agent's per-game rate ranges from **40.0% to 93.3%** — host ecosystems differ a lot in how well agents can operate in them.
- **70.0% of unresolved attempts end with the agent submitting its work as complete**; in at least **31.0%**, the agent reports that its own checks pass, yet the submission fails in the runtime.
- Failures concentrate at the **boundary between code and host**: interfaces the ecosystem does not provide, host conventions beyond the code, and logic not connected to the game's lifecycle.

## Relevance to Our Domain
A strong complement to SWE-bench-style notes: it quantifies the "agent says done, runtime says no" gap (70% premature completion claims) in a setting where self-verification is unreliable because the agent can't easily run the real host. The boundary-failure taxonomy (missing ecosystem interfaces / host conventions / lifecycle wiring) generalizes to any plugin-style software — IDEs, browsers, kernel modules — and should inform how we evaluate coding agents on embedded or host-dependent workloads.

## References
- Paper: https://arxiv.org/abs/2611.39516
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.39516
- Related KB notes: SWE-Bench Pro V2; "Higher-Scoring Coding Models Did Not Get More Work Done"; evidence interpretation in coding agents
