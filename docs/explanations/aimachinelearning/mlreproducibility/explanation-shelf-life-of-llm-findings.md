---
title: The Shelf Life of LLM Findings
diataxis: Explanation
domain: ai-machine-learning
topic: ml-reproducibility
source: 'arXiv: The Shelf Life of LLM Findings (arXiv:2612.14811)'
source_url: https://arxiv.org/abs/2612.14811
date: 2026-12-11
keywords:
- knowledge-base
- ml-reproducibility
- ai-machine-learning
- explanations
---
# The Shelf Life of LLM Findings

## Overview
Queen & Zou (arXiv:2612.14811, submitted 2026-12-09) run a **longitudinal re-evaluation of 50 published empirical findings about LLMs across 20 models from eight developers** (released July 2024 – September 2026). They implement paper-specific tests, verify reproduction against original results, and measure how much of each reference effect survives successive model releases. The headline: most published LLM failure-mode findings rot.

## Problem
Empirical LLM research heavily characterises specific failure modes (capabilities, risks, biases) but rarely revisits those claims as new model generations ship. Deployment decisions and public perception nonetheless rest on findings whose validity was established against models that no longer exist.

## Key Results
Of the 50 findings:
- **22 (44%) have expired**
- **17 (34%) have weakened**
- **8 (16%) persist**
- **3 (6%) have strengthened**
- Estimated **publication-to-expiration time ≈ 14.7 months** (median over expired findings).

Pattern by finding class:
- **All nine reasoning-related findings have expired or weakened** — reasoning failure modes are the most perishable.
- **Persistent/strengthened findings cluster in preferences and judgment**: sycophancy, evaluator self-preference, and nonuniform sampling behave like stable model properties that carry across generations.

## Methodological Contribution
A standardised protocol for re-evaluating empirical LLM claims across claim types — reproduce against original results, then measure the surviving fraction of the reference effect per model release — producing a "persistence map" over releases. The authors call for dynamically testing LLM failure modes rather than freezing them in papers.

## Method Detail & Extended Numbers (verified from paper/project page, 2026-12-11)
- **Effect normalisation**: each claim's outcome is rescaled to e_cm = (y_cm − d_cm)/(p_c − d_cm), where p_c is the paper's reported outcome and d_cm the "expiration value" (outcome expected if the effect were absent, e.g. 50% for a no-preference bias baseline). e = 1 matches the paper, e = 0 means gone, e > 1 strengthened (sign convention makes this direction-agnostic).
- **Verdicts**: expiration zone is e ≤ 0.2 (≤ one-fifth of the reference effect); a claim is *expired* when ≥2 recent models fall in the zone and they account for ≥half of reliably scored recent models (Mar 31 – Sep 30 2026 releases). Persists = fitted endpoint ≥ 0.8; strengthened = ≥ 1.5. Trend fits compare constant/linear/exponential/logistic curves by AICc with 500-bootstrap 95% intervals.
- **Survival curve (Kaplan–Meier over all 50 claims)**: 4% expired at 6 months post-publication, 16% at 1 year, 39% at 2 years; share still at full strength (e ≥ 0.8) falls 64% → 47% → 31% over the same windows. Individual expired-claim lifetimes range ~1 month to ~3 years (mean 15.7, median 14.7 months).
- **What expires vs persists**: expired claims are mostly *capability failures* optimised away in post-training — letter counting, arithmetic in other bases, middle-of-long-context retrieval, citation fabrication (55% → ≤11%), abandoning correct answers when challenged, leaking private details from meeting summaries. Weakened-but-alive: reversal curse, two-hop questions, multi-turn instructions, jailbreak/prompt-injection susceptibility, judges' length preference, invented package names. Persisting/strengthened cluster in preferences & judgment: judge self-preference, scoring accepted ≈ rejected papers, praising spun abstracts, flattery following user preference, nonuniform random-number generation, answering when the model should decline, left political lean (C21). The African-American-English harshness effect even *reverses* direction.
- **By vintage**: 11/21 claims from 2022–23 and 9/19 from 2024 have expired vs only 2/10 from 2025; four of the earliest tested claims still haven't expired.
- **Limitations flagged**: sample of claims and model panel are subsets; tests reuse original authors' experiments, not the full behaviour spectrum; alphaXiv reviewers note the test-item-familiarity (training contamination) skeptic objection is only partially addressed.

## Relevance to Our Domain
This should temper how the KB cites pre-2025 LLM-behaviour findings: treat failure-mode claims as having a ~1-year half-life, audit them when major model generations land, and give extra weight to the persistent classes (sycophancy, self-preference, sampling nonuniformity) when designing eval suites and agent guardrails. It also motivates versioning our own notes with the model generation they were validated against.

## References
- Paper: https://arxiv.org/abs/2612.14811
- Project page (interactive persistence maps): https://zou-group.github.io/llm-claims-shelf-life/
- Code/data: https://github.com/zou-group/llm-claims-shelf-life
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.14811

*Source verification (2026-12-11): all headline numbers verified against arXiv full text §3–4 and the project page; Kaplan–Meier shares and per-topic breakdowns added from those sources.*
