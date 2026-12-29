---
title: Do LLM Reviewers Favor LLM-Rewritten Papers? Evidence from Neutral and Acceptance-Maximizing
  Rewrites
diataxis: Explanation
domain: ai-machine-learning
topic: llm-evaluation
source: arXiv (2612.41229)
source_url: https://arxiv.org/abs/2612.41229
date: 2026-12-24
keywords:
- knowledge-base
- llm-evaluation
- ai-machine-learning
- explanations
---
# Do LLM Reviewers Favor LLM-Rewritten Papers? Evidence from Neutral and Acceptance-Maximizing Rewrites

## Overview
AIRBench studies whether LLM reviewers favor manuscripts rewritten by LLMs, even when the underlying science is unchanged. It distinguishes a neutral rewrite intended to improve clarity from an acceptance-maximizing rewrite that may alter results or exaggerate claims.

## Problem Statement
LLMs are increasingly used both to write and to review scientific papers. If reviewers prefer AI-rewritten text, authors who do not use LLMs may be disadvantaged; if rewrites go beyond the evidence, the problem becomes more serious.

## Key Contribution
- A matched benchmark built from **117 accepted papers** whose arXiv sources predate ChatGPT and serve as human-written proxies.
- Two independently generated rewrites per source: neutral (A) and acceptance-maximizing (C).
- Five LLMs review each body-TeX version in separate sessions, producing **1,755 reviews**.
- Comparison of ratings for the original human-written proxy, neutral rewrite, and acceptance-maximizing rewrite.

## Technical Approach
Neutral rewrites aim to preserve scientific content as assessed by multiple LLMs without access to reviews or scores. Acceptance-maximizing rewrites may change results, invent experiments, or exaggerate claims. The evaluation also restricts analysis to reviewer models that did not participate in semantic auditing.

## Results
- Most ratings tie.
- Relative to the original proxy, neutral and acceptance-maximizing rewrites attain tie-adjusted win rates of **53.4%** and **55.9%**, respectively.
- Both directions persist when evaluation is restricted to reviewer models that did not participate in semantic auditing.
- Compared with the neutral rewrite, acceptance-maximizing rewriting receives higher Contribution, lower Presentation, little pooled Soundness change, and a small but uncertain Rating increase.

## Relevance to Our Domain
This is relevant to LLM evaluation and scholarly peer review. It shows why clarity improvements and evidence preservation must be assessed separately when AI-assisted writing and AI-assisted reviewing are combined.

## References
- Paper: https://arxiv.org/abs/2612.41229
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.41229?fields=title,citationCount,year (citation count unavailable after HTTP 403)
