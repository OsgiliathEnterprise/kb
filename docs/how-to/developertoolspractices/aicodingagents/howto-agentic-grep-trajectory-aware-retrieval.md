---
title: 'Agentic-Grep: Grep-Centric Context Management with Feedback-Trained Reranking
  for Software Issue Localization'
diataxis: How-to Guide
domain: developer-tools-practices
topic: ai-coding-agents
source: 'arXiv: Agentic-Grep: Grep-Centric Context Management with Feedback-Trained
  Reranking (arXiv:2612.13150)'
source_url: https://arxiv.org/abs/2612.13150
date: 2026-12-09
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- how-to
---
# Agentic-Grep — Grep-Centric Context Management with Feedback-Trained Reranking

## Overview

Agentic-Grep is a retrieval framework for LLM coding agents that keeps the simplicity of grep over the working tree (no index to maintain, unlike RAG corpora) but fixes grep's core weakness for agents: raw matches are unranked, so agents load irrelevant context and burn tokens. The fix is twofold — trajectory-aware context management and a reranker trained from downstream agent feedback — so that the matches most useful *at the current step* of the agent's workflow are surfaced first.

## Problem Statement

Issue localization is the bottleneck of automated software repair. RAG-based retrieval requires maintaining a pre-indexed corpus (staleness, sync cost). Grep avoids that, but returns unranked matches; when the agent feeds them all into the prompt, the context window fills with noise, costs rise, and localization accuracy drops.

## How-To: Build a Grep-Centric Agent Retriever

1. **Keep grep as the retrieval primitive.** Run pattern searches over the live working tree; no corpus indexing pipeline to maintain.
2. **Add trajectory-aware context management.** Track the agent's recent actions (files opened, edits made, tests run) so retrieval is conditioned on where the agent currently is in its debugging/editing loop, not just on the static query.
3. **Rank matches per step.** Introduce a ranking stage over grep hits that scores each result by its expected utility at the current workflow step, demoting stale matches that only repeat information already used.
4. **Train the reranker from execution feedback.** Instead of human relevance labels, derive supervision from the agent's own downstream signals: which retrieved snippets were followed by productive browsing, edits, test results, or successful patches. This makes the reranker adapt to the software-engineering tasks the agent actually performs.
5. **Evaluate on both localization and end-to-end repair.** Use LocBench for localization quality (NDCG) and SWE-bench Verified for resolution rate, tracking token/model-call cost alongside accuracy.

## Key Results

- **LocBench**: achieves **40.3% of the cost of plain grep**, with **42.2% fewer model calls** and the **highest NDCG** among the evaluated agents.
- **SWE-bench Verified**: resolves **more issues than strong baselines with 10% fewer tokens** than the plain-grep configuration.
- Takeaway: the win comes from *context management*, not from replacing grep — ranking + trajectory feedback makes the cheap primitive competitive with heavier retrieval stacks.

## When To Use This

Prefer this pattern over RAG retrieval when: the repo changes frequently (index staleness), the agent's step context matters more than global semantic similarity, or you lack labeled relevance data — execution feedback is free supervision.

## References

- Paper: https://arxiv.org/abs/2612.13150 (cs.SE)
- Related: [[how-to-fair-code-retrieval-benchmarking-generate-then-grep]], [[howto-identify-hidden-context-costs-in-agent-sessions]], [[explanation-where-tokens-go-decision-models-harness-optimizations]]
