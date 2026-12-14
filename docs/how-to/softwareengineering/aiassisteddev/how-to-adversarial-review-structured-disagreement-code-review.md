---
title: Adversarial Review — Structured Disagreement for Grounded Agentic Code Review
diataxis: How-to Guide
domain: software-engineering
topic: ai-assisted-dev
source: arXiv
source_url: https://arxiv.org/abs/2608.18167
date: 2026-08-16
keywords:
- knowledge-base
- ai-assisted-dev
- software-engineering
- how-to
---
# Adversarial Review — Structured Disagreement for Grounded Agentic Code Review

## Overview

Early multi-agent LLM systems used role-separated teams, but scaling agent count yields diminishing returns on repository-level coding tasks; recent "subagent" paradigms treat agents as passive tools and lose the benefits of interaction entirely. Adversarial Review (AR) finds a middle ground: a *minimal* cooperative code-review protocol in which a main coding agent works with exactly two support agents — a **reviewer** that evaluates the code and a **critic** that audits the review through structured disagreement before the main agent edits. The central claim is that useful cooperation requires disagreement to be *minimal, structured, and evidence-grounded* — not more agents or richer communication.

## Problem Statement

- Large multi-agent teams give diminishing returns on repository-level coding tasks
- Treating subagents as passive tools removes the benefits of agent interaction
- There is no evidence for a lightweight middle ground that keeps the value of interaction without team overhead

## Key Contribution

- **Adversarial Review (AR)**: a 3-agent protocol — main coding agent + reviewer + critic — where the critic audits the review via structured disagreement before edits are made
- **False-consensus diagnosis**: on SWE-PRBench, naive AR exposes a failure mode where agents converge on agreement without sufficient evidence
- **One-prompt fix**: a single prompt iteration that adds *explicit disagreement* to the critic achieves the highest F1 among tested methods on SWE-PRBench
- **Fewer agents, better results**: AR outperforms a five-agent baseline while using only three agents

## Technical Approach

1. Main coding agent produces/edits code
2. Reviewer agent evaluates the code and produces a review
3. Critic agent audits the review through *structured disagreement* — it is prompted to challenge the review with evidence, not to agree
4. The main agent edits based on the reviewed-and-audited feedback
5. Iterate as needed; the protocol keeps exactly three roles with minimal communication

## Results

- **LiveCodeBench**: AR achieves the highest pass rate among tested methods, outperforming a five-agent baseline with only three agents
- **SWE-PRBench**: naive AR exposes the false-consensus failure mode; the single-prompt fix (explicit disagreement) achieves the highest F1 among tested methods
- **SWE-bench Verified**: AR improves over the baselines on repository-level coding tasks

## Relevance to Our Domain

AR is a directly actionable pattern for the AI-Assisted Dev topic (complementing the KB's other coding-agent notes, e.g. GSE):

- **3 roles beat 5 agents**: if you add reviewers to a coding agent, a minimal reviewer+critic structure with explicit disagreement outperforms larger teams at lower cost
- **False consensus is a named failure mode**: when agents agree, verify they agree *on evidence* — the single-prompt "dispute this" fix is a cheap, high-leverage change
- **Structured disagreement > more agents**: the design principle is that the *quality* of the interaction (minimal, structured, evidence-grounded) matters more than its quantity — a useful rule of thumb for any multi-agent coding setup

## References

- Paper: https://arxiv.org/abs/2608.18167
- PDF: https://arxiv.org/pdf/2608.18167
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2608.18167
