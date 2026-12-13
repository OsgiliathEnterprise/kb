---
title: Imitation Imports a Teacher's Mistakes; Selection Entrenches the Student's
  Own
diataxis: Explanation
domain: ai-machine-learning
topic: training-optimization
source: 'arXiv: Imitation Imports a Teacher''s Mistakes; Selection Entrenches the
  Student''s (arXiv:2612.11691)'
source_url: https://arxiv.org/abs/2612.11691
date: 2026-12-07
keywords:
- knowledge-base
- training-optimization
- ai-machine-learning
- explanations
---
# Imitation Imports a Teacher's Mistakes; Selection Entrenches the Student's Own

*Liang Yue, Lekai Chen, Alvaro Velasquez, Eric A. Vance, Ashutosh Trivedi. arXiv:2612.11691 (cs.LG; cs.AI; cs.CL), submitted 2026-12-07.*

## Overview
What actually crosses from teacher to student during post-training? Correct answers can't tell you — an imported correct answer is indistinguishable from one the student already knew. The teacher's *mistakes* can: each is a tracer with a known owner. The paper traces natural teacher mistakes through three post-training routes and derives a clean theory of which route imports errors and which entrenches them.

## Problem Statement
Distillation, fine-tuning on student samples, and answer-rewarded RL all transfer behavior from a teacher signal, but their error-propagation profiles are not understood — and accuracy metrics stay flat or improve while wrong-answer habits migrate.

## Key Contribution
- **Tracer methodology**: follow each of the teacher's natural mistakes on *new versions* of its training problem, tested against a randomized twin whose label is correct.
- **One organizing quantity**: $p$ = the probability the student already gives a given label. Proven: imitation (distillation) pulls a label with weight $1-p$ — hardest where the student never gives it — while any learner that *selects* among the student's own samples pulls with weight vanishing at $p=0$.
- **Two distinct failure modes**: distillation *imports* mistakes the student never made (even without sampling); selection cannot import, but *entrenches* mistakes the student already shares with its teacher by blocking the correction the rest of the data would deliver — while accuracy holds or rises.
- **Actionable audit rule**: audit the labels the student *partly agrees* with: removes 79% of the extra wrong labels it keeps on training problems (vs 21% for auditing where it disagrees) and yields 5.0 more points of reduction on new problems under RL.

## Results
Across GSM8K, MATH, and code: distillation imports without needing a single student sample, whereas selection acts only on what the student samples. Accuracy curves alone miss both failure modes.

## Relevance to Our Domain
Any pipeline that distills frontier models into smaller ones, fine-tunes on model-generated samples, or does RL with model-graded rewards is exposed: silently importing a teacher's errors and entrenching shared ones are both invisible to standard accuracy dashboards. The $1-p$ asymmetry and the "audit where you partly agree" heuristic are direct, cheap controls for ML-ops post-training workflows.

## References
- Paper: https://arxiv.org/abs/2612.11691
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.11691
