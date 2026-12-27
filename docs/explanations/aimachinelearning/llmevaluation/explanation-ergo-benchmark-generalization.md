---
title: 'Amazon Ergo: why benchmark wins do not imply coding-agent parity'
diataxis: Explanation
domain: ai-machine-learning
topic: llm-evaluation
source: HackerNews
source_url: https://surgehq.ai/blog/amazon-ergo-coding-benchmarks
date: '2026-12-26'
keywords:
- knowledge-base
- llm-evaluation
- ai-machine-learning
- explanations
---
# Amazon Ergo: why benchmark wins do not imply coding-agent parity

Surge AI reports that Amazon Ergo scored 74.2% on DeepSWE versus 71.3% for Claude Opus 5.5, but finished 26th of 27 models on Surge's sudo L7 behavioral coding benchmark. Inkling reportedly beat Ergo on sudo L7, 14.1% to 9.7%, and Opus beat Ergo on all 13 Surge benchmarks.

Other reported results include ComplexConstraints at 52.5% for $0.09 per task and DAYJOB: Law at 7.4% for $1.07 per task. The important point is that a win on one leaderboard does not establish general coding-agent capability.

## Benchmark generalization risk

Surge describes an experiment in which post-training on GDP.pdf improved GDPval performance and changed agents' research behavior: they gathered information earlier and became more efficient even on tasks without PDFs. That is evidence of generalization, but it also shows why repeated optimization against a benchmark can change behavior beyond the target task.

For an engineering team, the actionable evaluation is to use recent, difficult bugs from its own repository. Snapshot each repository immediately before the fix, run both models under the same tools and time budget, and compare valid merged pull requests rather than raw benchmark score. Include hidden tests and adversarial cases so a faster but incorrect patch is not accepted.

## References

- [Surge AI: Amazon Ergo benchmark comparison](https://surgehq.ai/blog/amazon-ergo-coding-benchmarks)
- [Surge AI: benchmark results](https://surgehq.ai/benchmarks)
