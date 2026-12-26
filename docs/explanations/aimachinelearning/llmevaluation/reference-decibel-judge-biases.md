---
title: Auditing LLM-as-a-Judge Biases in Decision Models
diataxis: Explanation
domain: ai-machine-learning
topic: llm-evaluation
source: 'arXiv: Auditing LLM-as-a-Judge Biases in Decision Models (arXiv:2612.41429)'
source_url: https://arxiv.org/abs/2612.41429
date: '2026-12-25'
keywords:
- knowledge-base
- llm-evaluation
- ai-machine-learning
- explanations
---
# Auditing LLM-as-a-Judge Biases in Decision Models

## Overview

DECIBEL audits decision models, also called System One models, which are LLMs trained to return each option's probability directly. Because systems act when a probability crosses a threshold, even a small cue-driven change can alter the outcome. The paper compares these models with their backbone LLMs to determine which judge biases survive training.

## Problem Statement

Generative LLM judges can favor answers based on position, majority, authority, or self-authorship. Decision models are trained from those judges' backbones, so it is unclear which biases they inherit and how training changes them. Aggregate benchmark accuracy does not necessarily expose these presentation sensitivities.

## Key Contribution

- The DECIBEL audit protocol and its available tests, requests, and judgments.
- An audit of 20 decision models for seven biases.
- Comparison of 19 open-weight models with their backbones.
- Probability measurements before and after a single detail changes, plus blind backbone-preference tests.

## Technical Approach

For the detail-sensitivity tests, the protocol reads an option's probability before and after one detail changes. For backbone preference, models judge blind pairs drawn from their backbone and an unrelated model. This separates sensitivity to irrelevant presentation details from preference for answers associated with a model family.

## Results and Reference Metrics

- Decision models favor the first open-ended answer, follow authority statements, and prefer their backbone's answers.
- On financial questions, authority backing the wrong option lowers accuracy from 79% to 53%.
- Training shrinks every cue's effect, but open-ended answer order and authority retain the largest share.
- The more a backbone prefers its own answers, the more its decision models do.
- Models from one backbone vary widely, so each needs its own audit before its probabilities drive decisions.

## Relevance to Our Domain

This is a reference for evaluating LLM-as-a-judge and decision-model pipelines. It provides concrete counterfactual and blind-pair tests for comparing judges and exposing backbone-dependent behavior.

## References

- Paper: https://arxiv.org/abs/2612.41429
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.41429?fields=title,citationCount,year
