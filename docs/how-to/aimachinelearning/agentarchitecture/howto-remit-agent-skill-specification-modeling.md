---
title: 'Which Rules Govern Which Actions: Specification Modeling of Agent Skills'
diataxis: How-to Guide
domain: ai-machine-learning
topic: agent-architecture
source: 'arXiv: Which Rules Govern Which Actions: Specification Modeling of Agent
  Skills (arXiv:2612.14628)'
source_url: https://arxiv.org/abs/2612.14628
date: 2026-12-10
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- how-to
---
# How to Model Which Rules Govern Which Agent-Skill Actions (Remit)

## Overview
Agent Skills are markdown documents that encode procedures, policies, and environment information for LLM agents. Today they are only **informally reviewed** before deployment, so there is no systematic way to tell whether a skill document actually complies with the rules it is supposed to enforce. The paper (Luan, Zheng, Lei, Yue, Dong, Sun, Wang — NUS group) formalizes **Specification Modeling**: given a skill package, model its interactions, declared rules, and rule applicability **with source evidence**, so you can identify which rules govern each action and which actions are ungoverned. An action is recorded as *ungoverned* only when **every declared rule** in the reviewed model is judged not to apply. The proposed method, **Remit**, combines static code analysis, LLMs, and human review.

## When to Use
Before shipping any Agent Skills bundle (e.g. `SKILL.md` files for coding agents) into an environment with binding rules — security constraints, data-handling policies, approval workflows — and you need auditable compliance evidence rather than a reviewer's gut feel.

## Procedure
1. **Enumerate the rules.** Collect the natural-language rules the skill must obey; treat each rule as the unit of verification, not the whole document.
2. **Static analysis pass.** Parse the skill document into its candidate actions/procedures to get a deterministic action inventory (what the skill can tell the agent to do).
3. **LLM rule-attribution pass.** For each action, ask an LLM which enumerated rules govern it, and for each rule whether the skill's text actually reflects it — producing a rule↔action map plus gap findings (rules missing from the skill).
4. **Human review of the findings.** Route disagreements and low-confidence attributions to human review; the paper's evaluation uses two independently developed corpora to test this loop.
5. **Track the three metrics.** Report (a) agreement with domain experts on the rule→skill mapping, (b) accuracy of governance judgments on individual actions, and (c) whether human review improves the judgments.

## Results (from the paper)
- Across **20 real Skill packages**, two answering LLMs using the reviewed models achieved macro-averaged accuracies of **86.4 % and 87.3 %**, versus **69.2 % and 72.5 %** when the same LLMs answered directly from source.
- Automatic and reviewed models also beat **other tools' static outputs** on matched packages and questions.
- Case study: identified rules plus additional source provisions guided **manual TLA+ modeling** of a skill script; model checking found paths violating the selected requirements.
- Venue: accepted at the **Agentic AI4SE track of SANER 2027**; code and data: https://github.com/luan-xiaokun/remit

## Verification
Cross-check the rule↔action map against expert labels on a sample before trusting it as a gate; a mapping that merely reproduces the skill's own wording (rather than governing rules) is a known failure mode this evaluation exposes.

## References
- Paper: https://arxiv.org/abs/2612.14628 (v1, 9 Dec 2026; cs.SE; 11 pp., accepted at SANER 2027 Agentic AI4SE)
- Authors: Xiaokun Luan, Xinyi Zheng, Feiran Lei, Guanzhang Yue, Jin Song Dong, Meng Sun, Kailong Wang
- Code & data: https://github.com/luan-xiaokun/remit
- Related: [[how-to-skillmint-reproducible-agent-skills]], [[how-to-traceforge-forensic-ownership-agent-skills]]
