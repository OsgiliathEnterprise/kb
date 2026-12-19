---
title: Curse of Corpus — Why AUROC Fails for Process Reward Models
diataxis: Explanation
domain: ai-machine-learning
topic: llm-evaluation
source: arXiv (2612.29403)
date: 2026-12-19
---
# Curse of Corpus: On the Insufficiency of Unsupervised AUROC Evaluation for Process Reward Models

## Overview
Process reward models (PRMs) that assign step-level scores for best-of-N reasoning selection are routinely benchmarked with unsupervised AUROC — treating "final-answer correctness" as the positive class and everything else as negative. This paper shows that metric is structurally unreliable: a single corpus-level label contaminates every intermediate step's score, so AUROC ends up rewarding *corpus-level cues* (topic, style, length) rather than genuine step-level discrimination.

## Problem Statement
The positive/negative assignment in unsupervised PRM evaluation is inherited from the final outcome. If a whole rollout is wrong, all of its steps are labelled negative even when many steps are locally correct. AUROC computed on that mixture measures how well the PRM detects "which corpus the answer came from", not whether it can spot a bad step.

## Key Contribution
- A systematic analysis showing unsupervised AUROC rankings of PRMs can **invert** under more reliable scoring protocols.
- Identification of the label-noise mechanism: outcome-derived labels applied at step granularity ("curse of corpus").
- A case study with **DeepSeek-PRM**, showing how conclusions about "the best PRM" change once corpus bias is controlled for.
- Practical guidance: step-level reward models need *step-grounded* evaluation (process labels, perturbation-based negatives), not outcome-labeled AUROC.

## Technical Approach
The authors re-score the same PRM families under controlled protocols — step-level ground truth where available, and perturbation-constructed negatives where not — and compare rank stability against the standard unsupervised AUROC protocol. Divergent rankings quantify how much of the AUROC signal is corpus-level artifact.

## Results
- Unsupervised AUROC proves insensitive — and sometimes misleading — for step-level quality.
- PRM leaderboard orderings differ materially between unsupervised AUROC and controlled evaluation.

## Relevance to Our Domain
Any pipeline that does best-of-N reranking, agent self-critique or reward-model-guided search implicitly trusts PRM benchmarks. This note documents why to demand step-grounded evaluation before adopting a reward model, complementing "Ask Twice" on cross-encoder calibration for RAG faithfulness.

## References
- Paper: https://arxiv.org/abs/2612.29403
- Related KB notes: how-to-ask-twice-bidirectional-faithfulness-evaluation
