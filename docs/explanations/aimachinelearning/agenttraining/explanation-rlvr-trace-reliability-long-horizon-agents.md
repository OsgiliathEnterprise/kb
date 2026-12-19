---
title: RLVR Makes Agents Win More, but Not Necessarily Reason More Reliably
diataxis: Explanation
domain: ai-machine-learning
topic: agent-training
source: 'arXiv: RLVR Makes Agents Win More, but Not Necessarily Reason More Reliably
  (arXiv:2612.06002)'
source_url: https://arxiv.org/abs/2612.06002
date: 2026-12-03
keywords:
- knowledge-base
- agent-training
- ai-machine-learning
- explanations
---
# RLVR Makes Agents Win More, but Not Necessarily Reason More Reliably

## Overview
Reinforcement learning from verifiable rewards (RLVR) reliably lifts the task success rate of language and vision-language agents — but this paper shows that outcome metrics hide a second, independent axis: how trustworthy the agent's *visible reasoning* actually is. Across an RLVR training run, the authors track "reasoning trace reliability" as its own target and find it does not automatically follow performance.

## Problem Statement
In interactive settings, observations and action outcomes accumulate turn after turn, so an agent must maintain a running account of the ongoing interaction. Those traces are what humans read for understanding and what auditors rely on for oversight. Yet standard RLVR evaluation only measures whether the task was completed — it says nothing about whether the reasoning written alongside the actions is grounded, coherent, or temporally consistent.

## Key Contribution
- Operationalizes **reasoning trace reliability** as a multidimensional target with three concrete rubrics:
  1. **Grounding** — does the reasoning reflect the current observation?
  2. **Coherence** — does the reasoning match the action actually selected?
  3. **Temporal consistency** — is the reasoning consistent with the interaction history so far?
- Systematically evaluates traces *throughout* an RLVR training run (not just at the final checkpoint), separating cross-training trends from within-checkpoint variation.

## Results
- Task performance and trace reliability can improve **together across training**, so RLVR is not inherently degrading reasoning quality over time.
- However, **within a fixed checkpoint**, trajectories that perform better are often *not* materially more reliable — success does not buy trustworthy reasoning at the trajectory level.
- Reliability **declines toward later interaction turns**, even along trajectories that ultimately succeed.
- Qualitative audits show agents frequently carry **stale or unsupported task-state beliefs** into later-turn reasoning after a failed action — the model keeps acting as if the earlier step had worked.

## Relevance to Our Domain
For anyone deploying or auditing long-horizon agents, this sharpens a practical point: a rising success rate is not evidence that oversight can be relaxed. Trace-level QA (grounding/coherence/temporal consistency) should be treated as a first-class metric alongside task reward, and multi-turn monitoring should focus on late-interaction turns and the window immediately after failed actions — exactly where stale beliefs accumulate. Pairs well with the trajectory-analysis survey in this topic and with trace-tampering work in agent security.

## References
- Paper: https://arxiv.org/abs/2612.06002
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.06002
- Authors: Wenhao Lu, Josua Spisak, Jae Hee Lee, Stefan Wermter
