---
title: 'Hacker News AI-Lab Sentiment: Classifier Agreement and Sampling Limits'
diataxis: Explanation
domain: ai-machine-learning
topic: llm-evaluation
source: HackerNews
source_url: https://www.adriankrebs.ch/hn-lab-sentiment/
date: '2026-12-25'
keywords:
- knowledge-base
- llm-evaluation
- ai-machine-learning
- explanations
---
# Hacker News AI-Lab Sentiment: Classifier Agreement and Sampling Limits

Adrian Krebs built a classifier to track Hacker News discussion about AI labs and model releases. The pipeline uses Kadoa (the author's startup) to extract, classify, and aggregate discussion, with Jev performing classification. This is an observational sentiment measurement, not evidence that a model is better or that sentiment causes adoption.

## Concrete methodology

- Jev agreed with Claude's labels on **86% of 125 comments** for lab scores and **81% of 210 comments** for model scores. Agreement with another model is not ground-truth accuracy.
- Lab scores use a random sample of up to **1,500 comments per lab per month** (400 before 2025), or **700 per week**. Months or weeks with fewer than 200 comments are averaged with earlier periods.
- Model scores cover the first **45 days** after release, require at least **40 ratings**, and use up to **400 comments per model per 15 days** in the after-launch view.
- “Google” and “Meta” alone are not sufficient mentions. A comment must name a relevant model, or mention Meta together with AI, to avoid counting unrelated uses of those words.
- About **4%** of comments in the last 12 weeks came from accounts younger than two weeks. Restricting to accounts older than a year changed a lab's weekly score by less than 3 points; removing the five largest threads usually changed it by about 2 points, but by up to 10 for Google.

![Diagram 1 — explanation-hacker-news-sentiment-classifier](explanation-hacker-news-sentiment-classifier-excalidraw-1.svg)

## Interpretation limits

Lab sentiment concerns the company; model sentiment concerns the model. The author explicitly says people can like Claude while disliking Anthropic, so the two scores should not be compared as equivalent quantities. Sampling, classifier agreement, thread dominance, and incomplete months all affect the resulting series. Use the dashboard as a signal for further investigation rather than as a causal or benchmark result.

## References

- [Adrian Krebs: Hacker News sentiment towards AI labs](https://www.adriankrebs.ch/hn-lab-sentiment/)
- [Kadoa](https://www.kadoa.com/)
- [Jev](https://typesafe.ai)
