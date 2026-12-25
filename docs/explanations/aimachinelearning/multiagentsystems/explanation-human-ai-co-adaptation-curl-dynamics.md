---
title: Human-AI Team Co-Adaptation — Why Teams Underperform Their Best Member (Curl
  Dynamics)
diataxis: Explanation
domain: ai-machine-learning
topic: multi-agent-systems
source: arXiv (2612.29398)
source_url: https://arxiv.org/abs/2612.29398
date: 2026-12-20
keywords:
- knowledge-base
- multi-agent-systems
- ai-machine-learning
- explanations
---
# Teaming Without Capitulation: Measuring How Human-AI Teams Co-Adapt

## Overview
The headline promise of human-AI teaming — a team that beats its best member — largely fails empirically: a meta-analysis of 106 experiments shows human-AI teams beat the human alone (Hedges' g = 0.64) but **lose to the better of human-or-AI alone (g = −0.23)**. Gombolay's answer is that the failure is not about competence: **co-adaptation itself makes teaming hard**. Each partner adapts by maintaining a mental model of the other, and the interaction of those two models can actively destabilize the team.

## Problem Statement
Why do teams of two capable partners systematically fail to reach (or stay at) the performance of their best member? Existing explanations — over-reliance, sycophancy, algorithm aversion — are correlational stories. The paper asks whether the *dynamics of mutual adaptation* are sufficient to explain the deficit.

## Key Contribution
- **A mathematical framework** modelling a team as two partners who each update via a mental model of the other, building on the pull/curl decomposition of game dynamics from multi-agent learning.
- **The curl insight**: the team's joint update splits into a *pull* toward equilibrium plus a *curl* — a rotational component that appears **when the two mental models disagree, even when both partners share the same goal**. Misaligned goals add further curl whenever the partners' task models let their actions interact.
- **Spiral-out condition**: when disagreement is large enough, curl rotates the team around its equilibrium every round; with large enough update steps the team spirals outward — teaming fails without either partner being wrong about the task.
- **Three separable team properties**: settling, model repair, and continued responsiveness are distinct — a team can stabilize by freezing its model (capitulation) while pretending to collaborate.
- **A robot-side correction** that lets the team settle at larger step sizes (under stated conditions) without changing either partner's model; plus two constructed teams that reach the same final position via different adaptation paths (both adapting vs. human holding a fixed push).
- Proposes a **model-dependent teaming index** and calls for evaluating *how* a team adapted, not just task performance.

## Technical Approach
Continuous/discrete two-player update dynamics with each player's best-response computed through their model of the other; curl is measured as the antisymmetric part of the joint update field. Results are theorems plus constructed counterexamples; links to over-reliance, sycophancy, and algorithm aversion are explicitly flagged as **hypotheses, not explanations**.

## Relevance to Our Domain
For agentic systems that collaborate with humans (copilots, review agents, ops assistants), the practical lesson is that human-side and agent-side adaptation policies must be co-designed: a responsive agent paired with a human updating their model of the agent can rotate the pair away from good equilibria. "Does the team settle, and does it stay responsive while doing so?" becomes an eval metric alongside task accuracy — an extension of multi-agent RL instability results into the human-in-the-loop regime.

## References
- Paper: https://arxiv.org/abs/2612.29398
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.29398
- Grounding stat: meta-analysis of 106 human-AI teaming experiments (Hedges' g = 0.64 vs human; −0.23 vs best member)
