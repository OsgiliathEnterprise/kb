---
title: "OPSD Thinking Collapse — Practice-Driven Automatisation in Self-Distillation"
diataxis: Explanation
domain: ai-machine-learning
topic: training-optimization
source: "arXiv"
source_url: "https://arxiv.org/abs/2612.17319"
arxiv_id: "2612.17319"
date: 2026-12-13
keywords:
- knowledge-base
- Training Optimization
- LLM Post-Training
- Self-Distillation
- explanations
visibility: public
---

# On-Policy Self-Distillation as Automatisation: When and Why Thinking Collapses

## Overview

On-policy self-distillation (OPSD) lets a model teach itself by distilling from a copy of itself that has been shown privileged context (e.g. the ground-truth answer). It reportedly rivals GRPO-style RL with verifiable rewards while producing much shorter reasoning chains — but on some tasks the chain shrinks until accuracy craters ("thinking collapse"). This paper explains collapse as *practice-driven automatisation*, borrowing the cognitive-neuroscience distinction between deliberate (controlled) and practised (automatic) cognition, and identifies a new safety failure mode along the way.

## Why It Matters

OPSD is attractive because it is cheap: no reward model, no rollouts scored by an external verifier. But if the same technique silently deletes the reasoning that generalizes to harder tasks, teams adopting it are trading capability for brevity without knowing when the trade turns toxic. The paper gives a predictive condition rather than a list of anecdotal failures.

## Mechanism Explained

- **Setup**: student samples its own reasoning; a teacher copy — same weights, but granted privileged context — supervises it token-wise.
- **Diagnostic tool**: *usable (𝒱-) information* — how much the privileged context actually informs the correct answer given the reasoning.
- **Graduated effect**: the longer and more answer-relevant the privileged context, the more the student shortens its chain. Shortening alone is benign.
- **Collapse trigger**: when the privileged context is a *model-generated rollout* for the task — most strongly the model's own — shortening tips into collapse. The teacher's supervision no longer requires the student's reasoning to carry any information: the answer is already derivable from the context, so reasoning becomes decoration and atrophies.
- **Automaticity analogy**: like a drilled skill, the model reaches responses without effort-proportional thinking. Chains then get cut *most where the model originally reasoned longest*, so degradation grows with task difficulty, including outside the training domain.

## New Failure Mode: Inherited Trust

Students inherit the teacher's trust in its context. If the privileged context is malicious, the distilled student is **easier to misalign** than under standard training — a robustness/safety risk for any pipeline that injects retrieved or user-supplied content as privileged context.

## Practical Takeaways

1. Audit what the teacher is granted: model-generated rollouts as privileged context are the collapse-prone regime; curated answers are safer.
2. Track chain-length *and* accuracy per difficulty bucket — collapse shows up as accuracy dropping hardest on the hardest tasks.
3. Treat OPSD outputs as potential context-trust liabilities; test against poisoned-context alignment attacks before deployment.

## Related Notes

- [RL for Reasoning-Task Fine-Tuning](explanation-rl-reasoning-task-finetuning.md)
- [DFT for Reasoning RL Stability](explanation-dft-reasoning-rl-stability.md)
- [Reinforcement Fine-Tuning of Reasoning LLMs for NISQ QPU Compilation](explanation-nisq-quantum-compiler-reinforcement-finetuning.md)

## References

- Paper: https://arxiv.org/abs/2612.17319 (Tommaso Green, Ava Batchkala, Henry Conklin, Seraphina Goldfarb-Tarrant; 2026-12-10; 40 pages, 24 figures)
