---
title: 'Where the Tokens Go: Decision Models and Harness Optimizations in a Production
  Coding Agent'
diataxis: Explanation
domain: developer-tools-practices
topic: ai-coding-agents
source: 'arXiv: Where the Tokens Go: Decision Models and Harness Optimizations in
  a Production (arXiv:2612.11850)'
source_url: https://arxiv.org/abs/2612.11850
date: 2026-12-09
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- explanations
---
# Where the Tokens Go: Decision Models and Harness Optimizations in a Production Coding Agent

## Overview

Most of the tokens billed to a coding-agent user are not chosen by the LLM but by the *harness* wrapping it — the scaffolding that assembles prompts, selects tools, and routes between models. This paper reports an unusually rare artifact: an inside measurement study of cost engineering in a shipping production terminal coding agent (**puq code**, developed by XON). It quantifies how harness design decisions inflate or reduce cost, and identifies classes of harness defects that silently re-bill context that was already paid for.

**Authors**: Hakan Torun, Ali Yılmaz. arXiv:2612.11850, 7 Dec 2026, cs.SE/cs.AI. 13 pages, 4 figures, 10 tables.

## Problem Statement

Coding agents are billed per token, but the literature documents model-side efficiency while almost nothing is published about what the cost problem looks like from *inside* a production agent. Harness-level levers — cache layout, tool-output digests, effort settings, model routing — are typically treated as engineering folklore rather than measured science, and single-task benchmarks mislead about their real effect.

## Key Contribution

- **Measurement study** over 504 test-graded multi-turn benchmark sessions, single-turn runs, and same-model comparisons against five other agents.
- **Taxonomy of harness levers**: *optimizations* (fixed rules — cache layout, digests of tool output) vs. *decisions* (made by a small decision model — which tools, search results, effort level, and model to use).
- **Growth model of prompts**: each call's prompt grows by the previous call's output (thinking included) plus 0.39–0.49 tokens per character of tool output.
- **Four classes of harness defects** that silently re-bill already-paid context; two numbers in every usage report expose them.
- **Whole-session evaluation methodology**: single-turn gains of 40–61% collapsed to within noise over full sessions, and several levers that saved tokens per call actually raised total session cost.

## Technical Approach

The authors instrument the puq code harness and ablate levers while holding model, effort, task prompts and tests fixed. Two lever families are evaluated separately:

1. **Optimizations** (deterministic rules): cut the cost of a twelve-turn session by **51% on Claude Opus 5.5** and **28% on Sonnet 5.5**.
2. **Decisions** (small decision model): the biggest single win was dropping effort from high to medium (**17–40% cost reduction**). The decision model itself costs under **0.1%** of a session.

With its model router choosing Sonnet, puq code completed a new real-world benchmark for **65% less** than Claude Code on Opus, with every test passing.

## Results

- 51% / 28% session-cost reduction from harness optimizations alone (Opus 5.5 / Sonnet 5.5).
- 17–40% further reduction from effort-down decisions.
- Roughly cost-neutral vs. Claude Code at equal settings; cheaper in short sessions under an everyday developer profile, and cheaper than three vendor CLIs in small samples.
- Critical methodological finding: **levers must be measured on whole sessions**, not single turns.

## Relevance to Our Domain

For anyone operating coding agents at scale (our AI-assisted-dev and agent-infrastructure coverage), this is a grounding result: cost is dominated by harness behaviour, cache misses, and re-billed context — not just the model. The "two numbers in every usage report expose them" heuristic gives a concrete cost-audit signal for any agent harness, and the decision-model-as-router pattern (0.1% overhead for 17–40% savings) is directly reusable.

## References
- Paper: https://arxiv.org/abs/2612.11850
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.11850
- Related in vault: Where the Tokens Go: Heat, Entropy and Error in Agentic Coding (companion empirical study, arXiv:2611.23375)
