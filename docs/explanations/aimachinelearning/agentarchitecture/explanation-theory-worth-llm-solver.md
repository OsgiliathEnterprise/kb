---
title: What Is a Theory Worth to an LLM Solver? Measuring, Inducing, and Merging Theories
  in Context
diataxis: Explanation
domain: ai-machine-learning
topic: agent-architecture
source: 'arXiv: What Is a Theory Worth to an LLM Solver? Measuring, Inducing, and
  Merging Theories (arXiv:2611.34751)'
source_url: https://arxiv.org/abs/2611.34751
date: 2026-11-28
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- explanations
---
# What Is a Theory Worth to an LLM Solver?

## Overview
Just as a mathematician equipped with the right theorem solves problems faster, this paper asks what a *stated theory* is worth when injected into an LLM solver's context — and whether the model can write that theory itself. The headline result: adding the correct theory to the context of Qwen3-14B nearly doubles pass@1 on pattern waiting-time problems (0.37 → 0.83) while simultaneously making correct solutions ~40% shorter, whereas length-matched worked examples provide no benefit at all.

## Problem Statement
Context engineering for LLM problem solving usually offers two options: retrieve worked examples (few-shot / RAG style) or state general principles (theory style). There has been little controlled evidence separating their value, and no measurement of whether a model can *induce* the needed theory from problem exposure — the distinction between genuine induction and parametric recall.

## Key Contributions
- A length-matched protocol isolating the value of theory vs. worked examples in context: theory raises Qwen3-14B pass@1 from 0.37 to 0.83 and cuts median tokens of correct solutions from 10.2k to 6.3k; worked examples of identical length do nothing.
- Evidence that theory value **decays with solver capability and budget** (gains of +0.46, +0.26, +0.07 as solver/budget grow); at long budgets the benefit is almost entirely "finishing within budget" — any solution that finishes is 98–100% correct.
- An induction-vs-recall test: unpublished theorems planted in custom probability families. A strong open model that explores training problems with code recovers 60% / 48% / ~0% of the oracle theory's gain on three planted families — sometimes finding the right formula but not the condition that makes it computable.
- **Merging beats single notes**: no induced theory note is complete, but merging several notes recovers 61% of the gain versus 47% for the best single note.

## Technical Approach
The authors run a solver under a fixed token-length budget across conditions (no context / worked examples / oracle theory). To separate induction from memorisation, they construct synthetic probability families with unpublished theorems, so any recovered "theory" must come from exploration rather than pretraining. Models are required to explore training problems with code before writing a theory note; several induced notes are then merged and re-evaluated.

## Results
- Theory-in-context: 0.37 → 0.83 pass@1 (Qwen3-14B), 10.2k → 6.3k median tokens.
- Gain shrinks to +0.07 for stronger solvers / longer budgets; correctness of *finished* solutions is ~98–100% everywhere.
- Induced theories recover 0–60% of oracle gain; merging multiple induced notes outperforms the best single note (61% vs 47%).

## Relevance to Our Domain
Direct guidance for agent and RAG design: when the task class admits a compact general principle, injecting the *theory* into context outperforms injecting examples — and cheaper (shorter solutions). For capable models with large budgets, the win shifts from correctness to completion-within-budget, so theory injection is most valuable exactly where budget-constrained agents live (structured output, tool loops, coding agents). The merge-multiple-drafts finding supports ensemble-style context generation: generate several candidate "strategy notes" and merge them rather than picking one best summary.

## References
- Paper: https://arxiv.org/abs/2611.34751
- Related in vault: [[explanation-moe-context-blocked-context-selection]] (agent-architecture)
