---
title: How Far Behind Are Open-Weight Models? Measuring the Lag with the Progress
  Index (Dec 2026)
diataxis: Explanation
domain: AI-LLM
topic: LLM-Models
source: HackerNews
source_url: https://sebastianraschka.com/blog/2026/how-far-behind-are-open-weight-models.html
date: 2026-12-04
keywords:
- knowledge-base
- LLM-Models
- AI-LLM
- explanations
---
# How Far Behind Are Open-Weight Models? Measuring the Lag with the Progress Index (Dec 2026)

Prompted by the December 2026 cryptography announcements, Sebastian Raschka quantified how far open-weight models trail the proprietary frontier, using a method that stays comparable across years of changing benchmarks.

![Open-weight lag to proprietary frontier](explanation-open-weight-model-lag-progress-index-dec2026.svg)

## The measurement problem

New model releases are evaluated on different suites, so raw scores from 2024 cannot be compared with scores from 2026. Raschka's solution is the **Artificial Analysis Progress Index v1**, which re-expresses models on a common scale across evaluation versions. On that scale he tracks two series:

1. A stepped line for the best publicly available proprietary score over time.
2. A dot for each major open-weight release, placed on the day its weights became public.

For each dot, the horizontal line goes back to the first day a (publicly available) proprietary model matched or exceeded that score. The difference between those dates is the **lag at release**.

## Findings as of December 3, 2026

- **Claude Fable 5.2** led the proprietary frontier with a Progress Index v1 score of **368**.
- **Kimi K3.1 Pro** led open-weight models overall with **337** — a level Claude Fable 5.1 had reached **93 days earlier** (about 3 months). The gap was only **64 days** when Kimi's weights came out on November 4, and widened to 93 days by December 3 as the frontier kept moving.
- **Amazon Ergo** led US open-weight models with **323** — a level Claude Fable 5 had reached **177 days earlier** (about 6 months). The gap was 175 days when Ergo's weights came out on December 1.

That puts the Chinese and US open-weight leaders about **3 months apart** by this measure.

## Historical lags at release

Several flagship open-weight releases were roughly **2 to 6 months behind** at launch:

| Open-weight release | Lag at weights release |
|---|---|
| Llama 3.1 405B | 71 days |
| DeepSeek-R1 | 130 days |
| Kimi K3 | 95 days |
| Amazon Ergo | 175 days |

## Why it matters

- **Self-hosting trade-offs are quantifiable.** The "open vs closed" decision is no longer qualitative: you can price the capability gap in months and check whether it is shrinking.
- **The frontier moves while weights catch up.** Kimi K3.1 Pro went from 64 to 93 days behind in 29 days — lag at release understates lag at any later date.
- **Caveats:** labs may have reached these scores earlier with private models, so public lags are upper bounds on the true research gap; and the Progress Index itself is one particular rescaling of heterogeneous evaluations.

## Related

- [[howto-choose-open-vs-closed-llm-and-fine-tune-from-base]] — decision framework for open vs closed model selection.
- [[explanation-glm-5-2-open-weight-models-self-hosting]] — self-hosting perspective on a specific open-weight release.
- [[../../ai-machine-learning/llm-evaluation/INDEX]] — broader LLM evaluation notes.

## References

- [How Far Behind Are Open-Weight Models? — Sebastian Raschka](https://sebastianraschka.com/blog/2026/how-far-behind-are-open-weight-models.html)
- [Artificial Analysis Progress Index v1](https://artificialanalysis.ai/evaluations/artificial-analysis-progress-index)
- [Raschka's LLM Architecture Gallery (Kimi K3.1 Pro card)](https://sebastianraschka.com/llm-architecture-gallery/#card-kimi-k3-1-pro)
