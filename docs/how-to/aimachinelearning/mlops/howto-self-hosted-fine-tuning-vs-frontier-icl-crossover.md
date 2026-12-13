---
title: 'Where Self-Hosted Fine-Tuning Overtakes Frontier In-Context Learning: A Measured
  Crossover on a Bounded Classification Task'
diataxis: How-to Guide
domain: ai-machine-learning
topic: ml-ops
source: 'arXiv: Where Self-Hosted Fine-Tuning Overtakes Frontier In-Context Learning:
  A Measured (arXiv:2612.03778)'
source_url: https://arxiv.org/abs/2612.03778
date: 2026-12-04
keywords:
- knowledge-base
- ml-ops
- ai-machine-learning
- how-to
---
# Where Self-Hosted Fine-Tuning Overtakes Frontier In-Context Learning: A Measured Crossover on a Bounded Classification Task

## Overview

"Should we fine-tune a model we host ourselves, or keep calling a frontier API with instructions in context?" is one of the most common ML-Ops/FinOps questions — and usually answered with vibes. Besanson measured it end to end on a bounded OpenOrca classification workload: accuracy, training and serving costs, latency, and prompt-cache behavior for a Llama-3.1-8B LoRA adapter trained on an owned laptop versus Claude Sonnet 5.5 with a reference manual in context. The result is a concrete crossover analysis rather than a verdict — the two arms are statistically tied on accuracy, and cost dominance depends entirely on your utilization and cache behavior.

## Problem Statement

The decision hinges on four quantities that are rarely measured together: task accuracy at matched effort, per-request API cost *including prompt-cache minimums*, self-hosted fixed cost amortized over query volume, and how each arm behaves when the task spec changes after deployment. Any one of them in isolation gives the wrong answer.

## How to Do It

1. **Define a bounded task and accuracy target.** Here: 949 classification items on OpenOrca with a 4k-token reference manual as the knowledge source.
2. **Train the self-hosted arm cheaply.** A Llama-3.1-8B LoRA adapter trained on an owned laptop took **6.1 hours** and **191 Wh** of CPU+GPU package energy. It answered 814/949 correctly versus 805 for Claude Sonnet 5.5 with the manual — a paired difference of +0.9 pp with a 95% bootstrap interval of −1.4 to +3.3, i.e. **statistically indistinguishable**.
3. **Account for prompt-cache minimums.** The frontier model scored 746 without the manual and 765 with its seven formatting rules alone — but that rules-only prefix fell *below the provider's caching minimum* and therefore cost **more per request** than the warm-cached manual. Tiny prefixes are not cheap; measure per-request cost, not token price.
4. **Compute the crossover at your real utilization.** At the study's full-utilization laptop allocation, the adapter recovered its fixed machine cost after **4,255 queries** against the cached manual and **7,333** against the no-document comparator. A dedicated server at 1% utilization had **no finite crossover** against the cached manual.
5. **Price context growth honestly.** Growing the manual from 4k to 64k tokens produced **no aggregate classification gain** on 200 matched items while cached cost rose **7.6×**.
6. **Budget for label drift.** When labels changed after deployment, the fine-tuned adapter kept its old answers on **83–88% of changed records**, while the frontier arm followed the updated manual. Fine-tuning bakes in the spec; ICL tracks it — until retraining.

## Results at a Glance

| Quantity | Self-hosted LoRA (Llama-3.1-8B) | Frontier API (Claude Sonnet 5.5) |
|---|---|---|
| Accuracy (949 items, with manual) | 814 | 805 (+0.9 pp, CI −1.4/+3.3) |
| Median TTFT | 0.38 s | 1.44 s |
| Crossover vs cached manual | 4,255 queries (full-utilization laptop) | — |
| Behavior on label change | kept old answers on 83–88% of changed records | followed updated manual |

The test inputs, per-record predictions, cost calculations, and offline scoring code are released (github.com/besanson/icl-vs-ft, tag v1.0.4).

## Relevance to Our Domain

This is a worked example of the *measurement method* for the fine-tune-vs-API decision — the thresholds themselves (4,255 / 7,333 queries) are specific to one task and one hardware point, and the accuracy gap is inside the confidence interval. What transfers: measure per-request cost including cache minimums, compute crossover at your actual utilization (not 100%), test context-length scaling for free gains, and treat spec drift as a first-class cost of fine-tuning. Pairs with the KB's smart model routing and LLM cost-reduction notes in `cloud-infrastructure/finops/`.

## References

- Paper: https://arxiv.org/abs/2612.03778
- Code/data: https://github.com/besanson/icl-vs-ft (tag v1.0.4)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.03778
