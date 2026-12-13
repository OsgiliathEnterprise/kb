---
title: Learning to Learn Experiential Knowledge
diataxis: Explanation
domain: ai-machine-learning
topic: agent-architecture
source: 'arXiv: Learning to Learn Experiential Knowledge (arXiv:2612.06319)'
source_url: https://arxiv.org/abs/2612.06319
date: 2026-12-05
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- explanations
---
# Learning to Learn Experiential Knowledge

## Overview
Language models remain poor at improving across a stream of tasks by learning from experience. This paper frames the gap as *experiential knowledge accumulation*: converting earlier task trajectories into reusable free-form text that improves performance on later tasks. Its answer, NoteTaker, is not a better memory harness but a learned memory-update policy — a separate "notebook model" trained to decide what to write down after each task, with credit assigned from the outcomes of subsequent tasks.

## Problem Statement
Memory harnesses and workflows help agents reuse experience, but they are insufficient alone: models tend to record task-specific details instead of abstracting the rules or procedures that generalize to future tasks. Static prompting ("write useful lessons") does not align what gets written with what later pays off — and the knowledge that matters often only pays off several tasks after it is recorded, so immediate-reward signals train the wrong thing.

## Key Contribution
- **NoteTaker**: a dedicated notebook model that rewrites a persistent notebook after each task, under a minimal harness that leaves the model free to decide what to retain.
- Two-stage training: SFT on teacher-generated notebook updates, followed by RL on short task streams where each update receives credit only from the rewards of subsequent tasks it can influence (causal accumulated reward).
- A 9B notebook model trained this way lifts average held-out success for a Qwen3.5-9B task solver from 33.6 to 53.8 on 40-task streams from AppWorld, ALFWorld, and MiniGrid — outperforming prior memory harnesses paired with the untrained model, as well as several much larger notebook models.
- Analysis showing causal accumulated reward learns more efficiently than the trajectory-outcome and next-task rewards used in prior work, because knowledge often pays off several tasks later.

## Technical Approach
The task model is frozen; only the notebook model is trained. Before each task, the task model reads the persistent notebook; after each task, the notebook model rewrites it based on the trajectory and reward. The core design decision is RL credit assignment: an update's reward is not the current task's outcome but the downstream outcomes that update could have influenced. This matches the reality of experience — a lesson recorded in task 5 may only pay off in tasks 12–20 — which is why immediate or next-task rewards under-train useful abstraction.

## Results
- Held-out success 33.6 → 53.8 (Qwen3.5-9B solver, 40-task streams).
- Gains transfer to held-out tools and environments, to trajectories produced by other task models, and to streams longer than those seen in training; they also transfer to other benchmarks in most cases.
- Causal accumulated reward outperforms trajectory-outcome and next-task reward baselines for learning efficiency.

## Relevance to Our Domain
For agent platform teams: this is evidence that memory should be a *trained policy*, not just a prompt convention. If you build long-horizon agents with persistent memory (see our notes on CoReMem, Jetriever, and MAPE self-rewriting memory), the takeaways are (1) separate the task model from the memory-update model so each can be optimized independently, and (2) credit memory writes by their downstream effect rather than by immediate task success. The causal accumulated reward recipe is also directly reusable in any delayed-reward RL setting in our agent-training coverage.

## References
- Paper: https://arxiv.org/abs/2612.06319
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.06319
