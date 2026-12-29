---
title: Which Repairs Would Have Failed? Partial Identification of Watermark Effects
  in Coding Agents
diataxis: Explanation
domain: software-engineering
topic: ai-assisted-dev
source: arXiv (2612.41014)
source_url: https://arxiv.org/abs/2612.41014
date: 2026-12-24
keywords:
- knowledge-base
- ai-assisted-dev
- software-engineering
- explanations
---
# Which Repairs Would Have Failed? Partial Identification of Watermark Effects in Coding Agents

## Overview

A watermark inserted into a coding agent's record is meant to preserve provenance, but the act of reading that record can also change the agent's behavior. This paper studies whether we can identify which successful repairs would have failed after the watermark was introduced.

## Problem Statement

A file read used to mark an agent log is not a neutral observation: it changes the information available to the agent. Standard paired-run comparisons may preserve broad outcome distributions while still concealing different counterfactual outcomes for individual successful histories. That creates a limit for attribution and for claims about what a provenance signal caused.

## Key Contribution

- The paper shows that two different pairings of runs can preserve policies and the joint law of test outcomes while assigning losses to complementary sets of successful histories.
- It distinguishes Bayes risk for prediction from both runs from minimax regret for attribution using the baseline alone.
- It computes sharp bounds on failure risk using bicausal optimal transport.

## Technical Approach

The analysis uses 612 pairs of six-step review policies on 34 selected SWE-bench Verified issues. Each pair's outcome table is fixed under shared random draws. The resulting bounds show how much success probability remains ambiguous when counterfactual failure risk is estimated from observable runs.

## Results

- Histories whose failure risk can lie on either side of a pair's mean account for 22.45% of baseline success probability.
- Requiring a five-percentage-point margin on both sides reduces that ambiguous share to 1.48%.
- Under squared loss, Bayes risk from both runs does not increase with history length; minimax regret for attribution from the baseline alone does not decrease.

## Relevance to Our Domain

This is a caution for coding-agent evaluation and provenance tooling: a watermark can provide a signal without making every causal attribution identifiable. Evaluation should report partial identification and ambiguity rather than treating paired outcomes as a complete counterfactual record.

## References

- Paper: https://arxiv.org/abs/2612.41014
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.41014?fields=title,citationCount,year
- Watermarking toolkit: https://github.com/xiaoyulics/wmtrace
