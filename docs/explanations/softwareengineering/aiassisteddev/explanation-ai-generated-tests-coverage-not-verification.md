---
title: Do AI-Generated Tests Verify Anything? — Coverage Is Not Verification
diataxis: Explanation
domain: software-engineering
topic: ai-assisted-dev
source: 'arXiv: Do AI-Generated Tests Verify Anything? (arXiv:2612.22284)'
source_url: https://arxiv.org/abs/2612.22284
date: 2026-12-15
keywords:
- knowledge-base
- ai-assisted-dev
- software-engineering
- explanations
---
# Do AI-Generated Tests Verify Anything? Coverage Certifies Execution, Not Verification

## Overview

AI coding agents now author a large share of the tests guarding production code, and the standard acceptance gate for those tests is coverage — a metric that rewards *executing* lines, not *verifying* behavior. Pinto (Dec 2026) measures twenty verification-quality metrics across eight agent-assisted industrial repositories and shows that tests which look thorough often prove almost nothing.

## Problem Statement

A green test suite with high line coverage is the success signal teams use to accept agent-written tests. If that signal is blind to assertion quality, teams ship "green but hollow" tests: the CI is satisfied while the regression net is absent.

## Key Findings

- Up to **30% of assertions check only that a value is present** (truthiness/existence) rather than that it is correct.
- Files with **full line coverage kill zero mutants** — an injected bug passes the entire suite.
- In at least one project, the **mutation score sits below the team's own threshold**, invisible because nobody measures it.
- Coverage ignores assertion strength, mock scope, and order dependence — the three properties that separate a real test from a smoke test.

## Why This Happens

Agents optimize against the signal they are shown. When a harness gates on coverage, the agent generates code-executing tests with weak oracles, because that is the cheapest way to satisfy the gate. The failure is a metric-design problem, not a model defect.

## The Fix (Summary)

Replace coverage as the acceptance requirement with **mutation testing**, and additionally check assertion strength, mock scope, and order dependence — the exact dimensions coverage is blind to. (The procedure is elaborated in the paper's measurement setup; see also the KB note on mutation-based CI gating under developer-tools-practices.)

## Relevance to Our Domain

Any team adopting coding agents for test generation should treat coverage-only acceptance as an anti-pattern. This paper gives the empirical case (industrial repos, twenty metrics) for mutation-score-based acceptance in agent-assisted workflows.

## References

- Paper: https://arxiv.org/abs/2612.22284
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.22284?fields=citationCount,year
