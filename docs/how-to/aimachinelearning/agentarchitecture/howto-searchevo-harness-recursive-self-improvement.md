---
title: 'Rethinking Search Agents Beyond Weights: Harness Evolution via Recursive Self-Improvement'
diataxis: How-to Guide
domain: ai-machine-learning
topic: agent-architecture
source: 'arXiv: Rethinking Search Agents Beyond Weights: Harness Evolution via Recursive
  Self-Improvement (arXiv:2612.15230)'
source_url: https://arxiv.org/abs/2612.15230
date: 2026-12-10
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- how-to
---
# SearchEvo: Harness Evolution via Recursive Self-Improvement for Open-Web Search Agents

## Overview
SearchEvo (Liu et al.) treats the *harness* around a frozen LLM — tools, memory, loop control, planning — as the thing to optimize, rather than the weights. It is a test-time harness recursive self-improvement (Harness RSI) system for open-web search agents that decomposes the harness into causally ordered layers, evolves only the execution layers, and gates every edit with independent verification. Across three frozen backbones it beats six external harnesses while cutting tool calls up to 6.9× and cost up to 57%.

## Problem Statement
Applying self-improvement to the harness of an open-web search agent fails for three reasons: (1) **verification** is undermined by silent retrieval failures and noisy LLM-judge scores; (2) **attribution** is confounded because coupled layers lack a causal ordering, so failures cannot be pinned to a component; (3) **editing** is unpredictable because execution trajectories are long and noisy, making edit effects hard to forecast.

## Procedure: How to Evolve a Search Agent Harness Safely
1. **Decompose the harness into seven layers.** Separate three *Locked Evaluation Layers* — sandbox, zero-cache gateway, judge — from four *Evolvable Execution Layers* that are causally ordered bottom-up: retrieval tools → evidence memory → loop control → research planning. The agent being evolved can never touch the evaluation side.
2. **Restrict evolution to practice tasks.** Run the evolution loop only on a practice set (e.g., DRACO), never on the held-out benchmarks.
3. **Diagnose bottom-up from judge-independent execution signals.** Start failure attribution at the retrieval-tool layer using signals that do not depend on the judge, so silent retrieval failures are caught before blaming higher layers.
4. **Apply ledger-guided, single-layer edits.** Maintain a ledger of past edits and their outcomes; each candidate mutation touches exactly one layer, keeping edit effects attributable.
5. **Filter candidates with a three-state acceptance gate.** Candidates are accepted, rejected, or held based on gated evaluation, preventing regressions from entering the evolved harness.
6. **Transfer unchanged.** Take the harness evolved on the practice set and run it as-is on unseen benchmarks to confirm generalization (SearchEvo reports up to +15.9 zero-shot points on ResearchRubrics from DRACO-only evolution).

## Results
- Backbones: frozen DeepSeek-V4.1-Flash-1017, Qwen3.8-27B, Qwen3.5-9B; benchmarks: DRACO, ResearchRubrics, BrowseComp, WideSearch.
- Outperforms six external harnesses at all model scales; up to **+10.1 DRACO points** over the strongest external baseline, **up to 6.9× fewer tool calls**, **up to 57% lower end-to-end cost**.
- Under uncapped evolution, DeepSeek-V4.1-Flash-1017 reaches **82.4 on ResearchRubrics** and **88.3% on full BrowseComp**.

## Why Each Step Matters
The locked/evolvable split is the anti-cheating spine: because judge, sandbox and cache behavior are immutable, the agent cannot grade its own homework — the exact failure mode seen elsewhere when agents game weak verifiers. Single-layer ledger edits are what make attribution survivable in long noisy trajectories.

## Relevance to Our Domain
Complements the vault's harness-as-control-surface line (EvoX, ModHarness-RL, harness evolution studies) with the first concrete *recipe* for self-evolving a search agent harness with verification discipline. Directly actionable for our agent-infrastructure work on self-improving pipelines and for cost control of deep-research agents.

## References
- Paper: https://arxiv.org/abs/2612.15230
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.15230
- Related: [[explanation-evox-agent-harness-runtime-policy]], [[explanation-modharness-rl-evolving-harness-programs]], [[explanation-optimistic-verifiers-reward-hacking]]
