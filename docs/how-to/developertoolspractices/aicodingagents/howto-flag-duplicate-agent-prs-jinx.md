---
title: 'Jinx: Explainable Duplicate Warnings for Pull Requests from Coding Agents'
diataxis: How-to Guide
domain: developer-tools-practices
topic: ai-coding-agents
source: 'arXiv: Jinx: Explainable Duplicate Warnings for Pull Requests from Coding
  Agents (arXiv:2612.07624)'
source_url: https://arxiv.org/abs/2612.07624
date: 2026-12-07
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- how-to
---
# Jinx: Explainable Duplicate Warnings for Pull Requests from Coding Agents

## Overview
Coding agents open many pull requests, and some redo work that is already open — costing maintainers a needless review. Jinx is an open-source GitHub Action and CLI that compares a new PR with every open PR in the repository and posts one comment naming likely duplicates, each with short plain-language reasons. It needs no API key and **never runs PR code**.

## Problem Statement
Agent-driven PR volume makes duplicate work a real maintenance cost. Text-similarity bots misfire on agent-authored descriptions (heavy boilerplate), and executing candidate patches for behavioral comparison is too heavy and too risky for a routine CI check.

## How-To: Catch Duplicate Agent PRs with Jinx
1. **Install the GitHub Action** on the target repository (or run the CLI locally). It compares each new PR against *all* open PRs and posts a single comment listing likely duplicates with plain-language reasons.
2. **Let it learn the repo's boilerplate.** Jinx learns and strips the boilerplate agents add to PR descriptions before comparing — a major source of false similarity for agent PRs.
3. **Configure signals.** It combines lexical similarity (optionally embedding-based) with code and link signals in a small logistic model, and lists only the reasons that actually raise a pair's score — explanations are evidence-grounded, not post-hoc.
4. **Skip the heavyweight models.** The paper reports that code embeddings, cross-encoder re-rankers, and LLM judges did *not* significantly improve ranking — the small logistic model over lexical/code/link signals is the sweet spot.
5. **Add agent-side pre-check.** A `precheck` command lets an agent run the same duplicate check *before* opening a PR — cheapest way to stop duplicate agent PRs at the source.
6. **Tune the warning threshold.** At its default threshold Jinx warns on only 29% of the large-repository duplicates — tune for your tolerance of noise vs. missed duplicates.

## Key Results
- On 341 maintainer-labelled duplicates from 8 large repositories: ranks the true duplicate first at **0.72**, in top five at **0.92** — **+7.3 points (95% CI +3.2 to +11.4)** over a rule matching shared issues and links.
- On historical agent PRs: false-alarm rate **1.9%** vs **4.5–5.5%** for three open-source duplicate bots (a link rule still ranks slightly better on that slice).
- No API key required; never executes PR code — safe for CI.

## Relevance to Our Domain
For teams whose agents (or contributors' agents) flood repos with PRs, this is a drop-in, no-LLM-cost CI guard with explanations maintainers can act on — and the negative result (embeddings/LLM-judges don't help) saves integration effort.

## References
- Paper: https://arxiv.org/abs/2612.07624
- Related in vault: `developer-tools-practices/ai-coding-agents/explanation-ai-slop-pull-requests-oss-study.md`, `developer-tools-practices/cicd-patterns/`
