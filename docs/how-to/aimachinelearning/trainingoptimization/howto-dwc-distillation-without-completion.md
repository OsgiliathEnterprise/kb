---
title: 'Distillation Without Completion: Decoupling On-Policy Distillation from Full
  Vocabularies and Full Rollouts'
diataxis: How-to Guide
domain: ai-machine-learning
topic: training-optimization
source: 'arXiv: Distillation Without Completion: Decoupling On-Policy Distillation
  from Full (arXiv:2612.07748)'
source_url: https://arxiv.org/abs/2612.07748
date: 2026-12-07
keywords:
- knowledge-base
- training-optimization
- ai-machine-learning
- how-to
---
# Distillation Without Completion (DWC): How to Speed Up On-Policy Distillation

## Overview
On-policy distillation (OPD) trains a student LM on its **own rollouts** with teacher supervision, avoiding the train-inference mismatch of offline distillation. Standard OPD, however, inherits two expensive habits: it evaluates **full-vocabulary KL at every token**, and — copying RL's episode loop — it **waits for every rollout to finish** before updating. DWC (Distillation Without Completion) shows neither constraint is inherent and removes both, raising token-training efficiency at no quality cost (in fact, slight quality gains).

## Problem When to Use
Use this recipe when distilling a student model from a teacher with on-policy rollouts and the pipeline is throughput-bound — especially on single-GPU budgets (the paper evaluates on one H100) — where dense output projections and rollout-completion waits dominate wall-clock.

## Steps
1. **Drop the full vocabulary.** Compute a **restricted forward KL** over a small *student-sampled* candidate subset instead of the full-vocab KL. This eliminates the dense output projection for both teacher and student — the dominant per-token compute in standard OPD.
2. **Don't wait for rollout completion.** Causal teacher feedback depends only on the current prefix, so submit **fixed-length windows early** for teacher scoring while generation continues.
3. **Trim long tails** with **stochastic boundary stopping** — randomly cut overly long rollouts at window boundaries rather than paying for their full continuations.
4. **Reuse recomputed prefixes** as cheap extra supervision — prefixes recomputed for a new window can be re-scored almost for free.
5. **Batch updates with lagged synchronization**: use multi-update windows and terminate at a **sync boundary** so stale-version rollouts don't force cross-version KV-cache rebuilds.

## Verification
Expected markers on an H100 single-GPU setup (paper numbers):
- Supervised token throughput **+29.1%** over Full OPD (**3,634 vs 2,814 obs/GPU-s**).
- Math-reasoning distillation completes **1.61× faster** (**3.32 h vs 5.36 h**).
- Six-benchmark macro-average accuracy improves from **53.41% to 55.02%** — speed came with a small quality *increase*, not a trade-off.

## Pitfalls
- Candidate-subset size is the key accuracy knob: too few sampled candidates and the restricted KL stops tracking the teacher — verify with a held-out full-KL estimate on a sample of tokens.
- Stochastic boundary stopping must be tuned with task length distribution; aggressive trimming hurts tasks where late tokens carry the answer.
- Lagged sync trades staleness for throughput; the sync-boundary termination is what keeps KV caches reusable — removing it reintroduces cache rebuild costs.

## Results
Code is public: https://github.com/dwe-lab/DWC (24 pages, 9 figures, 9 tables).

## Relevance to Our Domain
Distillation is the KB's go-to tool for small-model production (distilled trustworthiness repair, speculative-decoding drafter training). DWC removes the two biggest practical blockers of on-policy distillation — teacher projection cost and rollout serialization — making OPD viable at hobbyist/single-node scale, and its windowed/stochastic-stopping machinery transfers to RL pipelines with the same episode-loop overhead.

## See Also
- `ai-machine-learning/training-optimization/how-to-pocketrl-rlvr-single-gpu-training.md`
- `ai-machine-learning/agent-training/` — agent post-training notes

## References
- Paper: https://arxiv.org/abs/2612.07748
- PDF: https://arxiv.org/pdf/2612.07748
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.07748
