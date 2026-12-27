---
title: 'Mix Merge: Improving LLM Pre-Training by Merging Across Data Mixtures'
diataxis: How-to Guide
domain: ai-machine-learning
topic: training-optimization
source: arXiv
source_url: https://arxiv.org/abs/2612.34421
date: 2026-12-21
keywords:
- knowledge-base
- training-optimization
- ai-machine-learning
- how-to
---
# Mix Merge: Improving LLM Pre-Training by Merging Across Data Mixtures

## Overview
Mix Merge averages periodic checkpoints from several late-stage pretraining runs that started from a common checkpoint but used nearby data mixtures. It is intended to recover value from runs that would otherwise be discarded in favor of the single best run, without adding training compute.

## Problem Statement
Large pretraining pipelines often produce multiple final-stage runs with slightly different data mixtures. Selecting only the best run loses information about complementary mixtures. The method asks whether uniform weight averaging across those runs can produce a stronger base model while preserving a comparable token budget.

## Key Contribution
- Two checkpoint-selection rules: balanced selection across runs and global top-k selection.
- Uniform averaging of selected checkpoints, with candidate merge sizes evaluated on a validation suite.
- Separate fixed-total-token and complete-run evaluation settings, plus a local convex-optimization explanation.

## Technical Approach
Let θ₀ be the shared starting checkpoint and Θᵣ the periodic checkpoints from run r. For each candidate merge size k, balanced selection takes the top k/R checkpoints from each run by validation score; global selection takes the top k checkpoints across the union. The merged checkpoint is the uniform average of the selected weights. The procedure evaluates the merged candidates and returns the one with the best validation score.

## Procedure
1. Start all runs from the same pretrained checkpoint and record periodic checkpoints.
2. Score each checkpoint on the validation suite.
3. Choose a candidate set of merge sizes and apply either balanced or global top-k selection.
4. Uniformly average each selected set of checkpoint weights.
5. Evaluate the merged checkpoints on validation data and select the best candidate.
6. Compare against single-run checkpoint averaging under the same total-token accounting.

## Results
On the reported 124B MoE Ling-3.0-flash experiments at 600B tokens, the best single-run merge scores 66.62 on the paper’s average metric. Mix Merge reaches 67.23 under the fixed total-token budget (+0.61) and 67.75 when combining complete runs (+1.14). The 7.9B comparison shows much weaker gains, so scale and mixture similarity remain important limitations.

## Relevance to Our Domain
This is a practical training-optimization procedure for checkpoint merging. It is relevant to ML Ops and LLM pretraining, while the paper’s use of the same validation benchmarks for selection and reporting should be treated as a reproducibility caveat.

## References
- Paper: https://arxiv.org/abs/2612.34421
- HTML: https://arxiv.org/html/2612.34421
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.34421?fields=title,citationCount,year (lookup unavailable during this run)
