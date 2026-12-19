---
title: Training Language Models to Orchestrate Their Own Exploration
diataxis: Explanation
domain: ai-machine-learning
topic: agent-training
source: 'arXiv: Training Language Models to Orchestrate Their Own Exploration (arXiv:2612.13552)'
source_url: https://arxiv.org/abs/2612.13552
date: 2026-12-09
keywords:
- knowledge-base
- agent-training
- ai-machine-learning
- explanations
---
# Training Language Models to Orchestrate Their Own Exploration

## Overview
Wu, Qu, Setlur et al. (arXiv 2612.13552) identify a failure mode of scaled chain-of-thought reasoning — **exploration contraction**: as a CoT trace grows longer, an increasing share of the compute is spent re-developing and polishing approaches already attempted earlier in the same trace instead of trying genuinely new directions. Their answer is to train a dedicated **orchestrator LLM** (LOrE, "Learning to Orchestrate Exploration") that reasons about *which* directions to explore while separate worker agents execute those directions in parallel.

## Problem Statement
Simply adding a multi-agent layer on top of off-the-shelf LLMs does not fix exploration contraction. The authors find that existing models are poor orchestrators: they burn compute solving problems themselves instead of delegating, propose redundant research directions, and terminate exploration too early. These pathologies do **not** diminish with model scale, so naive orchestration yields only marginal gains over single-agent CoT.

## Key Contribution
- Names and quantifies *exploration contraction* as the mechanism that saturates test-time compute scaling in long CoT.
- Diagnoses three concrete orchestrator pathologies: self-solving instead of delegating, redundant direction proposals, premature termination.
- **LOrE**, a two-stage training recipe: (1) mid-training on synthetic rollouts that teach effective orchestration behaviors, (2) multi-turn RL combining downstream task rewards with an explicit **exploration bonus**.
- 9B and 27B orchestrators trained with LOrE sustain broader exploration and keep improving as test-time compute scales **beyond 1M tokens** on research-level benchmarks in CS, mathematics, and the natural sciences.

## Technical Approach
The system separates *deciding what to explore* from *executing an exploration*: the orchestrator never solves tasks directly but emits parallel exploration directions to worker agents. Stage one distills good orchestration from synthetic rollouts so the model learns the delegation policy before any reward signal. Stage two applies multi-turn RL where the reward mixes final task success with a bonus for novel exploration, directly penalizing the contraction pathology observed in vanilla CoT.

## Results
- Vanilla LLM orchestration: only minor improvements over simple CoT baselines.
- LOrE-trained 9B/27B orchestrators: continued accuracy improvement into the >1M-token test-time compute regime on research-level science benchmarks, where baselines plateau.

## Relevance to Our Domain
This is a blueprint for *training* the orchestration layer of agent systems rather than just prompting it. The exploration-bonus RL objective and the diagnose-then-train methodology (measure contraction, penalize it) apply directly to any long-horizon agent fleet, and the "orchestrator + parallel workers" topology is a reusable architectural pattern for test-time compute scaling.

## References
- Paper: https://arxiv.org/abs/2612.13552
- Related: [[explanation-optimistic-verifiers-reward-hacking]], [[explanation-modharness-rl-evolving-harness-programs]]
