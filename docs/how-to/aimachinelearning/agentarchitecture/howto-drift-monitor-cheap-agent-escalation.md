---
title: 'Drift Monitor: Calling a Smarter Model Only When a Cheaper Agent Drifts'
diataxis: How-to Guide
domain: ai-machine-learning
topic: agent-architecture
source: 'arXiv: Drift Monitor: Calling a Smarter Model Only When a Cheaper Agent Drifts
  (arXiv:2612.06122)'
source_url: https://arxiv.org/abs/2612.06122
date: 2026-12-04
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- how-to
---
# Drift Monitor: Calling a Smarter Model Only When a Cheaper Agent Drifts

## Overview

A concrete, reproducible method for watching cheap agents without paying frontier-model prices for every step: fine-tune a small open model (3.35B, tiny-aya-global) to score how far an agent's work has drifted from the user's request, and escalate to a stronger advisor model only when the score crosses a threshold. Artifacts are public (github.com/wb1936/drift-monitor).

## Problem Statement

Cheaper language-model agents are capable but drift more — they wander from what the user asked while still producing plausible work. The natural fix, asking a smarter model to review every step, costs more than the agent itself, so in practice cheap agents run unwatched.

## How It Works (the recipe)

1. **Train an external observer**: fine-tune a 3.35B open model to read an agent session from outside and emit *one digit* expressing how far the work has drifted from the request. The digit's probability distribution yields a 0–100 drift score.
2. **Construct contrastive training data**: pair each of 16 drift patterns with a near-identical on-course twin that differs *only* in what the user authorized, rendered at six levels of visibility; combine with 1,902 recorded real sessions — 90,365 rows total. The twin construction is what teaches "authorized vs unauthorized deviation" rather than "weird-looking work."
3. **Gate the advisor**: above a score threshold, call the stronger model; below it, let the cheap agent continue unwatched.

## Results

- On 770 held-out real sessions: AUROC **0.552 → 0.960**; false alarms on clean steps **100% → 5.4%**.
- Given the same prompt, two frontier models raise **5–6× more false alarms** at equal recall — the small fine-tuned monitor beats them at this task.
- On a live agent (256 sessions, 6 of 16 tasks unseen): the monitor-gated advisor removed every unrequested file the agent left behind (**2.48 per session → 0**), raised task-check pass rate **84% → 99%**, while using only **29%** of the advisor calls of per-turn review on drifting sessions and **2%** on clean ones.
- Reported failure modes: deletions, agents that refuse correction, and drift *inside* a requested file.

## Relevance to Our Domain

A cost-aware escalation pattern for agent fleets: instead of uniform per-step review (expensive) or no review (unsafe), spend frontier-model tokens proportionally to measured drift. The contrastive-twin data construction is the transferable technique — it isolates authorization from surface plausibility, which is exactly what generic LLM judges conflate. Complements the KB's model-routing and FinOps notes with a quality-triggered (not just cost-triggered) routing signal.

## References

- Paper: https://arxiv.org/abs/2612.06122
- Artifacts: https://github.com/wb1936/drift-monitor
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.06122
