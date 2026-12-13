---
title: 'Actions Without Reasons: Filling the Reasoning Gap in a Large-Scale Public
  Dataset of Real Coding-Agent Trajectories'
diataxis: How-to Guide
domain: developer-tools-practices
topic: ai-coding-agents
source: 'arXiv: Actions Without Reasons: Filling the Reasoning Gap in a Large-Scale
  Public (arXiv:2612.02919)'
source_url: https://arxiv.org/abs/2612.02919
date: 2026-12-04
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- how-to
---
# Actions Without Reasons: Filling the Reasoning Gap in a Large-Scale Public Dataset of Real Coding-Agent Trajectories

## Overview

Trajectories collected from deployed coding agents record what the agent *did* but almost never why. In the dataset studied by Wang, Owji, Yin and Liu — 20,000 sessions and 775K assistant turns — only **17.6 non-empty reasoning blocks appear per 100 turns**, meaning more than 82% of assistant turns carry no reasoning supervision at all. This paper (accepted at the NeurIPS 2026 Workshop on Transitioning from Pre-Training to Post-Training) shows the missing reasoning can be synthesized from the recorded actions, and releases **Trajector-SWE-20K**, a public dataset of 20,000 consented sessions that have been redacted, credential-screened, decontaminated, and deduplicated.

## Problem Statement

Post-training coding agents on real deployment trajectories is blocked by label scarcity: the expensive part (reasoning) is exactly what production logging omits for most turns. Teams either discard the unlabeled majority or inject hindsight-contaminated rationales written with full knowledge of the action — which teaches the model to rationalize rather than to plan.

## How to Do It

The paper's **action-grounded synthesis** method:

1. **Blind the writer**: show a writer model the context and the *kind* of the next action (e.g., "reading a file") but **not its arguments**.
2. **Generate several candidate rationales** for each empty position.
3. **Select with the student**: keep the candidate under which a frozen student model assigns the highest log-probability to the true action. Compare candidates **only within the same position** — cross-position score comparisons are invalid.

Two findings make the recipe safe to reuse:

- **The selection step is hindsight-sensitive.** Filtering rationales with a fixed threshold on the student-score strongly favors leakage: 49.6% of rationales written *with* the action visible pass the threshold, versus 1.6% of those written without it. If your pipeline ever lets the writer see the action, the filter will happily keep hindsight — keep candidates blinded.
- **Synthesis helps at matched budget.** Training a 7B student with the same token budget: keeping the native reasoning lowers held-out real-thinking perplexity by 18.4%, and adding synthesized reasoning at empty positions improves held-out action log-probability by **3.9% on average across seed pairs** — an effect that exceeds seed-to-seed variation.

## Results / Caveats

- The two metrics above are **proxies**: no downstream benchmark was run, and the selection step was not tested in isolation. Treat the 3.9% as evidence of signal, not a quality guarantee.
- Dataset hygiene (consent, redaction, credential screening, decontamination, deduplication) is part of the contribution — Trajector-SWE-20K is usable without re-doing that work.

## Relevance to Our Domain

For teams fine-tuning coding agents on their own logs, this is a ready-made procedure for turning an action-heavy corpus into reasoning-supervised data, plus a public baseline dataset. It pairs directly with the KB's SWE-Prime (trajectory selection) and WikiSkill (experience → persistent knowledge) notes: those decide *which* trajectories to use; this one recovers the *reasoning labels* the trajectories are missing.

## References

- Paper: https://arxiv.org/abs/2612.02919
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.02919
- Related KB notes: `developer-tools-practices/ai-coding-agents/` (SWE-Prime, WikiSkill, coding-agent failure prediction)
