---
title: 'RSIBench: Can AI Agents Improve Their Own Harnesses?'
diataxis: Explanation
domain: ai-machine-learning
topic: self-improving-models
source: 'arXiv: RSIBench: Can AI Agents Improve Their Own Harnesses? (arXiv:2612.41450)'
source_url: https://arxiv.org/abs/2612.41450
date: 2026-12-24
keywords:
- knowledge-base
- self-improving-models
- ai-machine-learning
- explanations
---
# RSIBench — Improving Agent Harnesses with Fixed Model Weights

## Overview
RSIBench studies whether an agent can improve the software harness around a fixed language model. The agent revises an open-source Pi harness from task trajectories, keeps a revision only when training tasks improve, and repeats the loop. The final harness is then measured on held-out tasks, which tests transfer rather than only local fitting.

This is distinct from RSIBench-Infra (arXiv:2611.24395), which evaluates agent-driven optimization of training and inference infrastructure.

## Problem Statement
Recursive self-improvement can look successful when each revision helps on the tasks used for selection. That does not establish that the new harness will help on unseen tasks or in another domain. Harness changes may also overfit trajectories or introduce regressions that a training-task score does not reveal.

## Key Contribution
- A repeated harness-evolution loop with model weights kept fixed.
- Selection based on training-task performance, followed by an explicit held-out evaluation.
- Seven models evaluated on 100 tasks spanning Terminal, Environment Learning, Software Engineering, and Science.
- A metric called RSI lift: final held-out score minus initial held-out score.

## Technical Approach
At each round, the agent uses observed trajectories to propose a harness revision. Training-task results decide whether that revision becomes the new baseline; the revised harness then supports further task solving and revision proposals. Final generalization is measured separately on held-out tasks.

## Results
- Claude Opus 5 obtains an RSI lift of **+8.33 percentage points** across held-out tasks.
- GPT-5.5 obtains only **+0.55 point** overall; its held-out Science result falls by **8.33 points** even though Science training tasks improve.
- Transfer varies by source and target domain, so a gain on training tasks is not sufficient evidence of recursive self-improvement.

## Relevance to Our Domain
RSIBench treats the harness as a persistent, evolvable artifact. It motivates held-out evaluation, cross-domain transfer checks, and regression testing when context management, tools, or feedback loops are changed.

## References
- Paper: https://arxiv.org/abs/2612.41450
- Project and artifacts: https://rsigym.org/
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.41450
- Related RSIBench-Infra: https://arxiv.org/abs/2611.24395
