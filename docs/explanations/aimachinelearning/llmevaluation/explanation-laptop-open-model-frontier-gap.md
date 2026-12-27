---
title: Laptop-sized open models trail the frontier by about 11 months
diataxis: Explanation
domain: ai-machine-learning
topic: llm-evaluation
source: HackerNews
source_url: https://epoch.ai/data-insights/laptop-open-models-eci-gap
date: '2026-12-26'
keywords:
- knowledge-base
- llm-evaluation
- ai-machine-learning
- explanations
---
# Laptop-sized open models trail the frontier by about 11 months

Epoch AI's December 21, 2026 refit of the ECI benchmark compares the capability of open-weight models below 40B parameters with models from the frontier. Small open models improved by about 13.5 ECI points per year, versus 17.2 points per year for frontier models. The average capability lag is therefore about 11.2 months, with a 90% interval of 9.8–12.2 months.

The gap widened from 6.3 months in January 2024 to 16.2 months in December 2026. Muse's Glimmer 1.5 30B reaches ECI 156.3, close to Opus 4.6 and Gemini 3.1 Pro in February 2026; Epoch's fit puts that capability around mid-2027 for Claude Fable at a similar level. This is a forecast, not a guarantee.

## Benchmark-specific lags

The average hides different rates of progress. Terminal-Bench has a 6.4-month lag, FrontierCode 5.0 months, CritPt 6.7 months, and SimpleQA 28.5 months. Across 29 open models, parameter count explains about 73% of SimpleQA variance.

Architecture changes can close some gaps: multi-token prediction, offloaded n-gram lookup, sparse or linear attention, layer looping, and mixture-of-experts models all change the compute and memory cost per unit of capability. Quantization and engine choice also affect laptop usability. Epoch's laptop test used a 48 GB M5 Pro, OhMyPi, 256k context, Splash 1.8.2, and `muse-inference`; different deployments are not automatically comparable.

## References

- [Epoch AI: laptop open models ECI gap](https://epoch.ai/data-insights/laptop-open-models-eci-gap)
