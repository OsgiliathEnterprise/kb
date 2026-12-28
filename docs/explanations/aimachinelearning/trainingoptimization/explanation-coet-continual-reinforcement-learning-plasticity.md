---
title: Improving Plasticity in Continual Reinforcement Learning via Orthogonal Equivalence
  Transformation
diataxis: Explanation
domain: ai-machine-learning
topic: training-optimization
source: 'arXiv: Improving Plasticity in Continual Reinforcement Learning via Orthogonal
  Equivalence Transformation (arXiv:2612.41191)'
source_url: https://arxiv.org/abs/2612.41191
date: 2026-12-24
keywords:
- knowledge-base
- training-optimization
- ai-machine-learning
- explanations
---
# Improving Plasticity in Continual Reinforcement Learning via Orthogonal Equivalence Transformation

## Overview

COET addresses loss of plasticity in continual reinforcement learning: over a sequence of tasks, an agent can gradually lose the ability to learn new tasks. Instead of relying only on an orthogonality penalty in the task loss, COET parameterizes hidden-weight updates through orthogonal equivalence transformations.

## Technical approach

For a hidden weight matrix `W`, COET applies updates of the form `W ← R W P`, where `R` and `P` are orthogonal. This preserves the matrix's initial singular values while allowing its singular directions to adapt to the current task.

The paper provides three construction routes:

- the matrix exponential;
- the Cayley transform;
- the polar retraction.

It also gives efficient approximations for these maps, with local error bounds under a common matrix-multiplication budget, and a consistent update rule intended to keep update magnitudes comparable across hidden layers.

## Results and limitations

The paper evaluates COET on MetaWorld, the DeepMind Control Suite, and Procgen. The abstract does not provide an aggregate numerical improvement, so the note does not invent one. The full text discusses comparative learning curves and ablations, but the results should be read as evidence for the evaluated settings rather than a guarantee of uniform gains across continual-RL tasks.

## Related work

- *Parseval regularization for continual reinforcement learning* (NeurIPS 2024): an orthogonal-regularization baseline discussed by the paper.
- *Reparameterized LLM training via orthogonal equivalence transformation* (POET, NeurIPS 2025): orthogonal reparameterization for language-model training.
- *Pion: a spectrum-preserving optimizer via orthogonal equivalence transformation*, [arXiv:2605.12492](https://arxiv.org/abs/2605.12492): a spectrum-preserving optimizer that informs the update-rule discussion.
- *Mitigating plasticity loss in continual reinforcement learning by reducing churn* (ICML 2025): a separate plasticity-preservation approach in the paper's related-work landscape.

## References

- Paper: Guodong Zheng et al., [arXiv:2612.41191](https://arxiv.org/abs/2612.41191).
- OpenAlex: [W7254690517](https://openalex.org/W7254690517); `cited_by_count = 0`, measured on 2026-12-27.
- Semantic Scholar did not return a usable citation count during this audit (HTTP 403/429).
