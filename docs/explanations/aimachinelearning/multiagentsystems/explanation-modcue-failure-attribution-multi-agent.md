---
title: ModCue — Model-Based Failure Attribution for LLM Multi-Agent Systems
diataxis: Explanation
domain: ai-machine-learning
topic: multi-agent-systems
source: arXiv
source_url: https://arxiv.org/abs/2612.26013
date: 2026-12-25
keywords:
- knowledge-base
- multi-agent-systems
- ai-machine-learning
- explanations
---
# ModCue — Model-Based Failure Attribution for LLM Multi-Agent Systems

## Overview
When a multi-agent LLM system fails, the first decisive error usually happened several turns earlier and silently propagated. ModCue answers the two attribution questions — **WHO** (which agent made the earliest decisive error) and **WHEN** (at which fault step) — without repeated LLM queries, ground-truth answers, task re-execution, fine-tuning, or white-box access. It does this by extracting observable step structure once per trace and then doing statistical model-based attribution.

## Problem Statement
Existing failure-attribution methods for LLM multi-agent systems require at least one expensive dependency: repeated LLM-as-judge queries, access to correct task answers, replaying the task, fine-tuning, or internals. None models observable step transitions as a stochastic process, so attribution is either costly or blind to propagation dynamics.

## Key Contribution
- **One-pass extraction**: pulls ⟨Agent, Action, State⟩ triples from each trace in a single LLM call.
- **Learned suspiciousness model**: from annotated failure traces, learns term-suspiciousness scores over fields and Action–State interaction terms; groups steps into abstract states; estimates a **discrete-time Markov chain (DTMC)** over those states.
- **Query-free attribution**: for a new trace, WHO = sum of normalized content scores per agent; WHEN = the top agent's step scores weighted by DTMC transition surprisal (rare transitions flag the fault point) — no further LLM calls.
- **Efficiency + accuracy**: on the Who&When benchmark across three LLM backbones, beat CHIEF, FALAT, and FAMAS on overall WHO and exact WHEN accuracy (68.37% WHO / 37.77% exact WHEN with DeepSeek-V4-Flash). Token reduction: **84.3%–85.2% over CHIEF**, **48.8%–53.2% over FALAT**, while **FAMAS used 241–289× as many tokens** as ModCue.

## Provenance & Baseline Context
- **Authors**: Ranjun Peng, Xuan Xie, Zhijie Wang. Submitted 2026-12-16 (v1), arXiv cs.AI (+ cs.SE), 643 KB.
- **Who&When benchmark** is from Zhang et al., *"Which Agent Causes Task Failures and When? On Automated Failure Attribution of LLM Multi-Agent Systems"* (arXiv:2505.00212, ICML 2025 / PMLR v267) — it introduced the WHO/WHEN attribution task; the official benchmark repo is `ag2ai/Agents_Failure_Attribution` on GitHub.
- The three baselines ModCue beats are all LLM-query-based: CHIEF and FALAT are iterative judge/query methods, FAMAS is the token-heavy outlier (241–289× cost) — the comparison is what makes the one-pass statistical approach operationally interesting.

## Technical Approach
The core idea is treating the multi-agent trace as observable state-machine data: cheap statistical structure (suspiciousness weights + transition surprisal) does the heavy lifting after a single structured extraction. Transition surprisal works as a fault locator because the decisive error typically creates an atypical state transition in the learned chain.

## Relevance to Our Domain
- Direct building block for **agent-observability pipelines**: post-hoc failure attribution that runs at fleet scale without judge-LLM token bills — the 84–85% token reduction is the operational differentiator.
- The WHO/WHEN framing maps cleanly onto incident triage for agentic workflows (which sub-agent, which step), complementing our OTel-for-agents and agent-sandbox notes.
- The DTMC-surprisal trick is reusable anywhere step sequences need anomaly localization without labels per new trace.

## References
- Paper: https://arxiv.org/abs/2612.26013
- DOI: https://doi.org/10.48550/arXiv.2612.26013
- HTML: https://arxiv.org/html/2612.26013v1
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.26013?fields=title,citationCount,year
- Who&When benchmark paper: https://arxiv.org/abs/2505.00212 (ICML 2025: https://proceedings.mlr.press/v267/zhang25cq.html)
- Benchmark repo: https://github.com/ag2ai/Agents_Failure_Attribution
