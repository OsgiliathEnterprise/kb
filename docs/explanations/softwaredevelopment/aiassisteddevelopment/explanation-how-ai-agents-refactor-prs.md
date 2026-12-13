---
title: How AI Agents Refactor, and How We Perceive It
diataxis: Explanation
domain: software-development
topic: ai-assisted-development
source: 'arXiv: How AI Agents Refactor, and How We Perceive It (arXiv:2612.17282)'
source_url: https://arxiv.org/abs/2612.17282
date: 2026-12-11
keywords:
- knowledge-base
- ai-assisted-development
- software-development
- explanations
---
# How AI Agents Refactor, and How We Perceive It

## Overview
AI coding agents are now embedded across software engineering workflows, including refactoring — but **we have limited understanding of how developers articulate refactoring needs to these agents in GitHub pull requests, and how the agents process and respond to refactoring-related PRs**. This empirical study closes that gap by comparing human-authored and agent-authored refactoring practice at scale.

## Study Design
- **Corpus**: **11,345 refactoring-related PRs** derived from the **AIDev dataset**, mined with text-mining over GitHub PRs for refactoring-related changes.
- **Agents compared** (five widely-used ones) vs human developers: **OpenAI Codex, Devin, GitHub Copilot, Cursor, Claude Code**.
- **Analysis framework — four questions per PR**:
  1. **What** — documentation: how the change is described.
  2. **Why** — intent: the stated motivation for the refactoring.
  3. **How** — the refactoring operation actually performed.
  4. **Impact** — review effort the PR imposes on humans.

The what/why/how/impact framing is itself reusable: it separates *how the need is expressed* (developer side) from *what the agent actually does* and *what it costs reviewers* — three things often conflated in agent-capability debates.

## Why This Matters (the conceptual point)
Refactoring is the sweet spot everyone assumes for coding agents: mechanical, verifiable-by-tests, low-spec ambiguity. This study tests that assumption empirically rather than by benchmark: real PRs, real prompts, real review effort. The developer-side "what/why" analysis is especially valuable — **how developers articulate refactoring intent to an agent** is the actual interface being studied, and prompt-writing habits are as much a determinant of agent refactoring quality as the model itself.

## Relevance to Our Domain
- Direct input for our **AI-assisted development and code-review notes**: if agent refactoring PRs carry different documentation quality or review effort than human ones, review policies (risk-based layered review, machine-checkable constraints) should be tuned accordingly.
- The AIDev dataset + the what/why/how/impact method is a template for auditing our own agent PRs (Codex, Copilot, Cursor all appear in the compared set — tools likely present in the user's workflow).
- Complements agent-centric SDLC experience reports in the vault: those cover process, this covers the fine-grained PR-level practice.

## References
- Paper: https://arxiv.org/abs/2612.17282 (cs.SE) — submitted 2026-12-10, 7 authors, DOI 10.48550/arXiv.2612.17282
- Related in vault: `software-development/ai-assisted-development/explanation-broker-workbench-agent-centric-sdlc.md`, `developer-tools-practices/code-quality/` topic
