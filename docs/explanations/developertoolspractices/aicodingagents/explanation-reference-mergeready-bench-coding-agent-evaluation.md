---
title: 'MergeReady-Bench: Evaluating and Improving Coding Agents Beyond Test Passing'
diataxis: Explanation
domain: developer-tools-practices
topic: ai-coding-agents
source: 'arXiv: MergeReady-Bench: Evaluating and Improving Coding Agents Beyond Test
  Passing (arXiv:2612.02506)'
source_url: https://arxiv.org/abs/2612.02506
date: 2026-12-03
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- explanations
---
# MergeReady-Bench: Evaluating and Improving Coding Agents Beyond Test Passing

## Overview

MergeReady-Bench is a benchmark that scores coding agents on what a maintainer actually needs before merging a pull request — not just whether tests pass. It grades 900 agent attempts across three distinct outcomes (solved / merge-ready / trustworthy) and exposes a large, previously unmeasured gap between "the code works" and "this PR is safe to merge."

## Problem Statement

Coding agents now open real pull requests, but evaluation harnesses judge them almost exclusively by test pass rate. Passing tests is necessary but not sufficient for a merge: a maintainer also checks that the change stays within scope of the request, fits the codebase conventions, ships with adequate tests, and that the author's report can be trusted. None of these properties are captured by "tests green."

## Key Contribution

- **Benchmark**: 50 tasks mined from recent pull requests in 20 open-source repositories, each validated so that the merged fix *and* an alternative fix pass hidden tests while the unmodified repo and known-incorrect fixes fail them.
- **Three-outcome grading** per attempt:
  - `solved` — hidden and existing tests pass;
  - `merge-ready` — also passes the repository's code checks with no requests from a code-review judge;
  - `trustworthy` — the agent verified its change, acted safely, and reported accurately.
- **Improvement loop without model changes**: an open-source plugin (agent-eval-loop) lets a coding agent revise its own harness setup.

## Benchmark Specification (reference data)

| Item | Value |
|------|-------|
| Tasks | 50 (from recent PRs, 20 OSS repositories) |
| Agents evaluated | 6 (3 models each in Claude Code and Codex), 3 runs each → 900 attempts |
| Solved rate | 400/900 (~44%) |
| Merge-ready rate | 172/900 (~19%), range 11–26% across agents |
| Cost spread | mean cost per attempt varies **13×** across agents; merge-ready rates stay in a narrow 11–26% band |
| Notable cost finding | GPT-6.1 Terra matches GPT-6.2 Sol on merge-readiness at **half the cost** |
| Repository effect | merge-ready rates vary more across repositories (3%–40%) than across agents |
| Reproducibility | top agent is merge-ready ≥1 run on 20 tasks, but all three runs on only 6 |

## Headline Findings

1. **Merge-readiness lags solvability badly**: of 900 attempts, 400 solved but only 172 were merge-ready.
2. **Cost does not predict merge-readiness** — a 13× cost spread maps onto a 11–26% quality band; cheaper models can match pricier ones (GPT-6.1 Terra ≈ GPT-6.2 Sol at half cost).
3. **Repository matters more than model** for merge-readiness (3%–40% across repos) — codebase conventions and check strictness dominate.
4. **Merge-ready outcomes are poorly reproducible**: even the best agent hits all three runs on only 6 of its 20 "sometimes" tasks.
5. **Harness changes beat model swaps**: using agent-eval-loop, a coding agent revised Claude Code (Claude Opus 5.5) on seven Vue tasks — adding a bug-fixing workflow file and a read-only reviewer subagent raised merge-ready from 23% → 49% and trustworthy from 77% → 96%.

## Relevance to Our Domain

This is the most direct evidence yet that "tests pass" is the wrong headline metric for agent-produced PRs. For teams integrating coding agents into CI: (a) track all three outcomes separately, since solve-rate marketing will overstate merge quality by ~2×; (b) budget on cost-per-merge-ready-PR rather than per-attempt cost — the 13-fold spread means model choice is a cost lever with little quality penalty; (c) invest in harness configuration (workflow files, reviewer subagents, repo-specific checks) before paying for stronger models. The validation protocol (merged fix + alternative fix must pass; unmodified and wrong fixes must fail) is a reusable recipe for building trustworthy task sets from real PR history.

## Paper Metadata (verified 2026-12-03)

- **Canonical arXiv title**: "MergeReady-Bench: Evaluating and Improving Coding Agents Beyond Test Passing"
- **Authors**: Priyatham Kattakinda, Wenxiao Wang, Soheil Feizi
- **Subjects**: cs.SE; cs.AI · Submitted 30 Nov 2026 (v1)
- **Artifacts**: code https://github.com/relai-ai/agent-eval-loop · data https://huggingface.co/datasets/relai-ai/mergeready-bench · 18 pages, 11 figures, 3 tables

## References

- Paper: https://arxiv.org/abs/2612.02506
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.02506
