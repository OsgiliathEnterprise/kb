---
title: 'Copied and Perturbed: A String-Based Likelihood-Ratio Membership Inference
  Attack on LLM In-Context Table Synthesis'
diataxis: How-to Guide
domain: security-privacy
topic: llm-privacy
source: 'arXiv: Copied and Perturbed: A String-Based Likelihood-Ratio Membership Inference
  (arXiv:2612.02259)'
source_url: https://arxiv.org/abs/2612.02259
date: 2026-12-04
keywords:
- knowledge-base
- llm-privacy
- security-privacy
- how-to
---
# Copied and Perturbed: A String-Based Likelihood-Ratio Membership Inference Attack on LLM In-Context Table Synthesis

## Overview

LLMs increasingly generate tabular synthetic data via in-context learning — a privacy-preserving alternative to training-based generators. But the standard privacy audit for such systems is membership inference (MIA), and existing MIAs search for *dense regions of feature space*. That misses how LLMs actually leak: they emit tables as **text**, so they memorize categorical values and digit patterns verbatim and reproduce them with small numeric perturbations — a signal that lives in string space, not feature space. Ward, Harkes, Katsiuba, Farn, Datta and Chothia introduce **String-LRA**, a black-box MIA targeting exactly this behavior, and show it beats every corresponding baseline across 9 generator families on 34 datasets.

## Problem Statement

Feature-space MIAs assume the memorization signal is geometric (unusual combinations of numeric/categorical values). LLM in-context synthesis leaks differently — exact string copies plus neighborhood perturbations of real records' digit patterns — so feature-space attacks under-detect, and teams auditing LLM synthetic-data pipelines get false comfort.

## How to Do It

The String-LRA audit procedure:

1. **Fit character-level reference models**: build Witten-Bell character tries at character and digit level on a reference sample (a small dataset of plausible population values suffices).
2. **Score each synthetic row as a string**: for every value, compute the likelihood ratio weighing whether it was *reproduced from target records* — exactly, or within a numeric-string neighborhood — versus drawn at random from the population distribution.
3. **Rank rows by the ratio** and measure AUC against known membership labels.

This is black-box: only generated output strings are needed. No access to the generator model, no shadow models.

## Results

- On a benchmark of **9 generators × 34 datasets**, String-LRA outperforms existing string-space attacks *and* the strongest corresponding feature-space baseline (10 attacks total) on AUC for **every** generator family.
- Ablations: insensitive to hyperparameters, works with small reference samples, runs in **~1 second of CPU time**, and is model-agnostic.
- At tested shadow budgets it matches shadow-model attacks that assume access to the generator plus far more compute.
- The study also documents *how* LLMs differ behaviorally — some copy exactly, others perturb — and finds **many common defenses offer little protection** against string-space inference.

## Relevance to Our Domain

For teams deploying LLM-based synthetic data (health records, financial tables, any regulated domain), this changes the audit recipe: membership-inference testing must operate in **string space**, not feature space, or it systematically under-estimates leakage. The ~1-second black-box cost makes it practical as a continuous pipeline check rather than a one-off study. Pairs with the KB's other LLM-privacy notes (KV-cache shuffling recovery, training-data theft via logit-based extraction) — together they map the full surface from inference-time outputs to model internals.

## References

- Paper: https://arxiv.org/abs/2612.02259
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.02259
- Related KB notes: `security-privacy/llm-privacy/` (KV shuffling recovery, logit-based training-data theft, subliminal leakage)
