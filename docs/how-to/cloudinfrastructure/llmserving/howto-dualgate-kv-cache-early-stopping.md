---
title: DualGate — KV-cache probes for safe early stopping in reasoning models
diataxis: How-to Guide
domain: cloud-infrastructure
topic: llm-serving
source: arXiv
source_url: https://arxiv.org/abs/2612.41054
date: 2026-12-24
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- how-to
---
# DualGate: Early Stopping for Reasoning Language Models

## Overview
DualGate is an adaptive early-stopping framework for reasoning language models. It separates two questions that are often conflated: whether a reasoning trace has become redundant, and whether stopping would still produce a correct answer. It requires agreement between a redundancy gate and a learned correctness probe before ending generation.

## Problem Statement
Reasoning models may continue thinking after their answers have stabilized, but convergence does not prove correctness. Generating trial answers to decide whether to stop adds decoding overhead and can complicate state restoration in hybrid recurrent architectures. A single redundancy signal is therefore not enough to make an early stop safe.

## Key Contribution
- Uses representation drift, relative KV norm, and page-level cache similarity to detect sustained redundancy.
- Activates a learned, read-only correctness probe only after redundancy is detected.
- Queries KV caches from full-attention layers instead of generating trial answers.
- Stops only when both gates agree, avoiding trial decoding and state rollback.

## Procedure
1. Monitor the reasoning trace for sustained redundancy using representation drift, relative KV norm, and page-level cache similarity.
2. Once redundancy is detected, activate the second gate: a learned read-only probe over the KV cache of full-attention layers.
3. Use the probe ensemble to estimate whether stopping would yield a correct answer.
4. End reasoning only when the redundancy and correctness gates agree; otherwise continue generation.
5. Evaluate both accuracy and token savings, including offline replay and live serving, rather than treating early stopping as a purely speed optimization.

This is the conceptual procedure reported by the paper. Implementation-specific probe architectures and thresholds are not specified in the abstract.

## Results
In offline replay on Qwen3.5-9B, using checkpoints subsampled by completed trace length, the three-probe ensemble saved 72.1% of total tokens on GSM8K, 43.1% on MATH-500, and 13.8% on AIME. The paired 95% accuracy-delta lower bounds exceeded -1 percentage point on each benchmark. In a separate live test on 16 paired problems with a 2K cap, DualGate produced a 1.59× speedup.

These results are scoped to the tested model, checkpoints, benchmarks, and live setup; they do not establish that every reasoning trace can be stopped safely.

## Relevance to Our Domain
DualGate is relevant to LLM serving because it links cache inspection with generation control. It offers a concrete pattern for reducing reasoning-token cost while explicitly measuring accuracy deltas, and it avoids the trial-decoding and rollback machinery required by alternative early-stopping designs.

## Evaluation and implementation caveats

- On Qwen3.5-9B, 79.4% of thinking tokens on GSM8K and 83.0% on MATH-500 occur after answer stabilization. A fixed 8,192→2,048-token cap improves GSM8K accuracy from 93.5% to 95.0% but drops AIME accuracy from 46.7% to 13.3%.
- Gate 1 uses class-balanced logistic regression to predict redundancy; Gate 2 predicts correctness of a forced answer and calibrates on separate roots. The paper uses frozen zero-overlap splits and read-only KV access on full-attention layers.
- Offline replay selects checkpoints using completed trace length, so its candidate schedule contains future information. Only the separate live loop directly tests online scheduling; the small 16-problem live test reported 1.59× speedup.

## References
- Full text: https://arxiv.org/html/2612.41054v1
- Paper: https://arxiv.org/abs/2612.41054
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.41054?fields=title,citationCount,year (citation count unavailable; HTTP 429)
