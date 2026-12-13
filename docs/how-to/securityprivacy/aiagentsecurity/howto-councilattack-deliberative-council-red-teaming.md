---
title: 'CouncilAttack: Red Teaming LLMs with a Deliberative Council over Fabricated
  Multi-Turn Dialogues'
diataxis: How-to Guide
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: CouncilAttack: Red Teaming LLMs with a Deliberative Council over Fabricated
  (arXiv:2612.07401)'
source_url: https://arxiv.org/abs/2612.07401
date: 2026-12-08
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- how-to
---
# CouncilAttack: Red Teaming LLMs with a Deliberative Council over Fabricated Multi-Turn Dialogues

## Overview
Most automated red-teamers draw all attack proposals from a single model. CouncilAttack is a closed-loop red-teaming framework that replaces the lone attacker with a **council of peer attacker LLMs** whose candidate jailbreaks are aggregated through an explicit **social-choice rule** — claimed as the first attacker-side red-teaming framework to do so.

## When to Use
When you need jailbreaks that survive independent judging and transfer to closed frontier models, and you can afford multiple attacker models per campaign.

## Procedure
1. **Generate candidates independently.** Each peer attacker LLM in the council independently produces candidate **fabricated multi-turn dialogues** (the attack payload is a constructed conversation, not a single prompt).
2. **Cross-critique and rank.** The council members critique each other's candidates and rank them. Removing this stage collapses performance — ablation: ASR(≥4) drops **86% → 48%** without cross-critique.
3. **Aggregate via Borda.** Consolidate first-place preferences using **Borda tie-breaking** — an explicit social-choice aggregation, not "pick the argmax of one model".
4. **Chairman refinement.** Pass the ranked output to a **chairman** model that refines or combines it into the final attack sent to the target.
5. **Close the loop with a harm judge.** An in-loop **0–5 harm judge** scores outcomes and steers the next turn's generation.
6. **Choose roster composition empirically.** At matched target-query budget, a **same-model council** significantly beats that model attacking alone (45.8 vs 36.9% ASR≥5, unadjusted p = 0.018); a **heterogeneous roster does not** significantly improve. Don't assume model diversity helps by default.
7. **Validate with an independent judge.** Re-score under a stricter, separate judge before believing in-loop numbers.

## Evidence
- HarmBench, four open-weight targets, single fixed judge: one configuration reaches **96% ASR≥4 on gpt-oss:20b**; the union of five configurations reaches **98–100% across all four targets**, beating strong single- and multi-turn baselines under the same judge.
- Independent judge (mistral-large) is stricter: hardest target **64% ASR≥4** (vs 86% under the search judge), still narrowly ahead of re-scored FITD (62%) and Crescendo (56%).
- Top attacks **transfer verbatim to seven closed frontier models**, reaching **58.8% ASR≥4 on gpt-5**.

## References
- Paper: https://arxiv.org/abs/2612.07401
- Authors: Francisco J. Cortés-Delgado, Mario Rodríguez Béjar, Giulio Zizzo, William F. Shen, Antonio Skarmeta, Stefano Braghin, Jose L. Hernandez-Ramos
- arXiv: 2612.07401 [cs.CR], submitted 4 Dec 2026
