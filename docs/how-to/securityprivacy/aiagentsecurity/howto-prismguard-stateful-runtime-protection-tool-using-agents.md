---
title: 'Signals, Not Verdicts: Stateful Runtime Protection for Tool-Using Agents'
diataxis: How-to Guide
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: Signals, Not Verdicts: Stateful Runtime Protection for Tool-Using
  Agents (arXiv:2612.06137)'
source_url: https://arxiv.org/abs/2612.06137
date: 2026-12-04
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- how-to
---
# Signals, Not Verdicts: Stateful Runtime Protection for Tool-Using Agents

## Overview

PrismGuard (cs.CR) is a runtime protection framework for tool-using agents that replaces the monolithic "block/allow" verdict with **structured risk signals**. The core diagnosis: existing monitors couple context handling with verdict generation. As transcripts grow, truncation drops early constraints and raises false alarms; as autoregressive decoding gets slower, it hardcodes a single blocking policy. PrismGuard decouples the two — a stateful tracker maintains *what is true so far*, a question-conditioned guard scores *typed safety questions* in one forward pass (zero decoded tokens), and deterministic rules combine the signals into whatever blocking policy operators want.

## Problem Statement

Tool-using agents run multi-step workflows under varying risk tolerances, and the monitor sits on every step's critical path. Two structural problems:
1. **Context drift**: growing or truncated transcripts lose early user constraints → false alarms late in long runs.
2. **Policy rigidity**: a single autoregressive "is this safe?" decoding bakes one blocking policy into the model; changing strictness or covering a new domain means retraining/re-prompting.

## The Architecture (How-To)

1. **State Tracker** — incrementally summarize *confirmed* history into two isolated, verdict-free fields:
   - **Task Intent**: user goals and restrictions (the constraints that must survive long transcripts).
   - **Execution Environment**: action progress plus source-tagged observations.
   Pending tool arguments are kept **literal** (not summarized), so the guard always sees exactly what would execute. Generative state compression here is what cuts false positives: early constraints persist instead of being truncated away.
2. **Signal Guard** — question-conditioned scoring: the guard reads (state, pending call, typed safety questions) in **one forward pass** and scores all legal answer options in parallel with **zero decoded tokens**. This is both fast and policy-flexible.
3. **Deterministic rule layer** — operators combine the signals into block/allow decisions, tune blocking strictness per deployment, or **append new questions for unseen domains without retraining** (e.g., three privacy questions added to a frozen guard).

## Results

- Up to **91.02% F1** across four offline action-safety benchmarks; outperforms baselines by up to **10.60 F1 points** on multi-step STAC attacks.
- Generative state compression cuts false-positive rates by up to **22.95 pp** over fixed truncation on every benchmark.
- Unseen contextual privacy risks (PrivacyLens): appending three questions to the frozen TS-Bench Guard yields **75.13% F1 at 10.73% FPR** — beating prompt-adapted baselines by 3.89–49.75 F1 points with 57.63 pp lower FPR than persistent security memory.
- Closed-loop deployment with host replanning (Qwen3.6): attack success drops **36.58% → 8.26%** on AgentDojo and **36.36% → 15.19%** on AgentDyn, while retaining **89.41% benign utility** at a mean Guard wait of **138.7 ms** — 5.2× to 115× faster than baselines.

## Relevance to Our Domain

This KB has accumulated many agent-security notes (intent-aware protection, envelope-layer defenses, adaptive injection stressors). PrismGuard's contribution is architectural: the signal/verdict separation makes the monitor *composable* — state handling, question coverage, and blocking policy become independently tunable layers. The "append questions without retraining" property is a practical answer to the recurring problem of new attack domains appearing faster than model updates can ship, and the closed-loop numbers (AgentDojo/AgentDyn with 89% benign utility retained) are among the better utility-preservation results in this topic.

## References

- Paper: https://arxiv.org/abs/2612.06137
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.06137
- Authors: Tiancheng Zhu, Mingjie Chen, Mingxue Zhang, Tian Gao, Rui Yang, Yuxuan Xi, Chaohui Xu, Shifeng Peng, Shuang Huang, Junhua Liu, Cong Liu, Guoping Hu, Kui Ren
