---
title: 'LEAH: Jointly Training LLM Agents to Act and Revise Their Harness'
diataxis: How-to Guide
domain: ai-machine-learning
topic: agent-training
source: arXiv (2612.36154)
source_url: https://arxiv.org/abs/2612.36154
date: 2026-12-27
keywords:
- knowledge-base
- agent-training
- ai-machine-learning
- how-to
---
# LEAH: Jointly Training LLM Agents to Act and Revise Their Harness

## Overview

LEAH trains an agent both to perform environment actions and to revise its harness during execution. The harness structures context and mediates tool interaction; it can contain instructions, skills, or memory. The paper's central idea is that a harness revision can influence many later actions, so revision and execution need separate but coupled credit signals.

## When to Use This

Use this approach when an agent needs to adapt its context during a task but a fixed harness is too rigid. It is most relevant to agentic RL experiments where harness edits are episode-local and the model is trained to decide when an edit is useful.

## Procedure

1. **Start from a common base harness and an empty editable state.** Each episode begins with the same fixed base and no episode-local edits.
2. **Choose revision or execution at each step.** A revision may add, edit, delete, or leave an entry unchanged. The revision persists within the episode and is reset between episodes; the environment, action semantics, reward, and success criteria cannot be changed by a revision.
3. **Estimate value at two decision points.** Use separate value estimates before revision and after revision. Revision credit reflects the value of the execution context created by the edit; execution credit is evaluated relative to that context.
4. **Train both policies jointly.** The paper uses coupled generalized advantage estimates and a clipped PPO objective, with hierarchical credit assignment rather than one flat advantage for every decision.
5. **Evaluate against fixed-harness and flat joint-training baselines.** This separates the benefit of joint learning from the benefit of hierarchical credit assignment.

## Key Contribution

LEAH treats the harness as part of the training problem. It uses two advantage estimates: one for the revision decision and one for the environment action under the resulting harness. The paper also reports that model and harness can co-adapt, with revisions becoming more relevant and actionable.

## Results

The paper reports **96.43% success on ALFWorld**, a **65.48 task-goal-completion score on AppWorld Test-Normal**, and a **76.04% average success rate on MedAgentGym** for the evaluated setup. LEAH outperforms training with a fixed harness and joint training without hierarchical credit assignment. These are the authors' reported benchmark results, not a guarantee of transfer to other harnesses or tasks.

## Relevance to Our Domain

LEAH is relevant to agent infrastructure and agent training because it makes the harness an explicit, learnable object rather than a static prompt wrapper. It also illustrates a broader evaluation requirement: compare joint training, fixed-harness training, and alternative credit assignment before attributing gains to a particular mechanism.

## References

- Paper: https://arxiv.org/abs/2612.36154
- Full text and formal credit-assignment details: https://arxiv.org/html/2612.36154
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.36154
