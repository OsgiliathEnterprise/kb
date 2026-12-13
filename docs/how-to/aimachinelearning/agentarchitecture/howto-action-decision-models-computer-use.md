---
title: Action Decision Models for Computer Use
diataxis: How-to Guide
domain: ai-machine-learning
topic: agent-architecture
source: 'arXiv: Action Decision Models for Computer Use (arXiv:2612.11711)'
source_url: https://arxiv.org/abs/2612.11711
date: 2026-12-07
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- how-to
---
# Action Decision Models for Computer Use

## Overview
Action Decision Models (ADMs) tackle a specific failure of computer-use agents: choosing a *plausible-looking* action does not guarantee task progress. An ADM learns **action preferences** — a reusable signal for comparing competing next actions — that serves double duty: better decisions at test time (ranking candidate actions) and better actor training (preference data for the policy itself).

## When to Use
Use this recipe when a computer-use/web agent produces reasonable individual actions but stalls or meanders on multi-step tasks — i.e., the bottleneck is action *selection among plausible candidates*, not action *generation*.

## Procedure
1. **Collect competing actions**: at decision points, sample several candidate next actions from the current actor.
2. **Build a teacher with privileged lookahead**: let a teacher model briefly simulate/execute short continuations of each competing action and compare their outcomes. Privileged information (the future) makes the comparison far more reliable than asking a critic to guess.
3. **Distill preferences to a student**: train a student to predict those action preferences using *only* the current observation and interaction history — no lookahead at inference. The student becomes a lightweight decision head.
4. **Deploy for test-time scaling**: at each step, score candidate actions with the ADM and select the preferred one (voting/reranking over the actor's samples).
5. **Reuse the preferences for actor improvement**: feed the same preference labels into offline preference training (e.g. DPO-style) or use them as reward shaping in online RL — the labels are decoupled from any one deployment.
6. **Right-size the head**: a compact ~4M-parameter decision head can match a 4B decoder's web success while cutting system FLOPs by ~40% — try the small head first.

## Measured Outcomes
- ADM-based decisions improve mean task success by **>5%** with local browsers and **7.2%** under stealth browsers, including **~10%** on WebVoyager (across three web benchmarks).
- Qwen3.5-9B SFT with ADM reaches **60.1%** success on OSWorld-Verified.
- Preference reuse improves success by **5.7%** via offline preference training and up to **8%** over outcome-only baselines in online RL on Online-Mind2Web.

## Gotchas
- The teacher's advantage comes from privileged lookahead; a student trained on unguided preference labels will not reproduce it — the comparison quality is the product.
- Preferences are reusable *across* test-time and training loops only if collected from the current actor's distribution (on-policy candidates), otherwise the head ranks actions the actor never samples.

## References
- Paper: https://arxiv.org/abs/2612.11711
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.11711
- Related: `ai-machine-learning/agent-training/how-to-grounded-policy-learning-computer-use-agents.md`, `ai-machine-learning/agent-architecture/explanation-seer-shared-decision-models-deep-research.md`
