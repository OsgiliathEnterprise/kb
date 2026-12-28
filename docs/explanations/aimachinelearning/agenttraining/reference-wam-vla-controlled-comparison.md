---
title: WAM Beats VLA on Most Tasks — controlled comparison of video supervision
diataxis: Explanation
domain: ai-machine-learning
topic: agent-training
source: arXiv
source_url: https://arxiv.org/abs/2612.41454
date: 2026-12-28
keywords:
- knowledge-base
- agent-training
- ai-machine-learning
- explanations
---
# WAM Beats VLA on Most Tasks in a Controlled Comparison

## Overview

This study compares a world action model (WAM) and a vision-language-action model (VLA) while holding the action expert, demonstrations, and training schedule constant. That control makes the effect of video supervision easier to isolate than in comparisons where backbones and data pipelines also differ.

## Problem Statement

Published comparisons often conflate pretrained backbones, action-expert designs, and training data. It is therefore difficult to determine whether a WAM's advantage comes from future-frame video prediction or from unrelated differences between systems.

## Key Contribution

- Pairs Qwen3-VL-8B and Wan2.2-TI2V-5B backbones with the same independently trained 638M-parameter flow-matching action expert.
- Uses the same robot demonstrations and training schedules for Q-VLA and W-WAM.
- Predicts future frames only during W-WAM training, so both policies emit actions from the current observation at inference.
- Reports task-level wins, perturbation results, real-world trials, and data-scaling behavior.

## Technical Approach

The comparison starts from two pretrained backbones of comparable scale; Wan2.2 includes a frozen 5.7B-parameter UMT5-XXL text encoder. Each backbone is paired with the identical action-expert design and trained under matched conditions. Ablating future-video supervision tests whether the WAM advantage persists without video prediction. A further variant lets the action expert attend to future video tokens during training and inference.

## Results

- W-WAM wins 62 of 114 tasks across LIBERO, RoboTwin, and RoboCasa, with 20 ties, and has higher overall success on all three benchmarks.
- Under perturbations, it wins 29 of 40 LIBERO-Plus tasks and 32 of 40 LIBERO-Pro tasks.
- On four real-world tasks, completion is 78% versus 72% normally and 40% versus 26.67% with distractors.
- Video supervision adds 10.65–16.00 percentage points across six benchmark and data-scale settings; without it, W-WAM trails Q-VLA in all six.
- Attending to future video tokens adds another 0.50–4.67 points over standard W-WAM.
- On RoboCasa, doubling demonstrations while halving epochs raises W-WAM from 60.25% to 64.92%, while Q-VLA falls from 57.25% to 51.50%.

## Relevance to Our Domain

The paper is a useful reference for agent-training experiments: a controlled backbone/expert comparison and an explicit video-supervision ablation provide stronger causal evidence than headline benchmark scores alone.

## References

- Paper: https://arxiv.org/abs/2612.41454
- PDF: https://arxiv.org/pdf/2612.41454
- Code: https://github.com/iPPLab/WAM-vs-VLA
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.41454
