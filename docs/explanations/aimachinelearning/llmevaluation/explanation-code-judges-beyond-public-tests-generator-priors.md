---
title: What Do Code Judges Add Beyond Public Tests and Generator Priors?
diataxis: Explanation
domain: ai-machine-learning
topic: llm-evaluation
source: 'arXiv: What Do Code Judges Add Beyond Public Tests and Generator Priors?
  (arXiv:2612.05399)'
source_url: https://arxiv.org/abs/2612.05399
date: 2026-12-04
keywords:
- knowledge-base
- llm-evaluation
- ai-machine-learning
- explanations
---
# What Do Code Judges Add Beyond Public Tests and Generator Priors?

## Overview

This paper (cs.SE) isolates the marginal value of a language-model *judge* in code generation pipelines. The setup is common: a system writes several candidate programs for one problem, runs them against the public examples, and must return exactly one. When multiple candidates pass, the public tests cannot separate them — yet some may still fail on untried inputs, so the final choice matters. The authors hold each candidate pool fixed and change *only* the chooser (uniform sampling, generator-prior rule, or an LM judge), scoring every choice against hidden tests that no chooser ever sees. The result: judges help, but most of the apparent gain is already available from cheap rules — filter to public passers first, then judge.

## Problem Statement

LM judges are widely deployed as the tie-breaker among passing candidates, but their measured gains conflate three things: (1) the residual ambiguity left by public tests, (2) prior knowledge about which generator produced each candidate, and (3) genuine discriminative judgment. Without separating them, it is impossible to know whether a judge is earning its inference cost or just re-deriving what the test suite already told you.

## Key Contribution

- A controlled evaluation protocol: fixed candidate pools, swapped choosers, hidden-test scoring — so each chooser's contribution is measured in isolation.
- Prospective study on **1,450 Codeforces and contest-jury problems**: DeepSeek judging raises acceptance from about 74% to 78% on the 1,057 problems with a public passer; part of this gain depends on the time limit.
- The gain is small overall because most pools leave little choice. Where passing programs mix accepted and rejected ones, the judge picks an accepted program **87–97%** of the time vs. **56–67%** for uniform choice.
- Restricting the choice to public passers was *never worse* than judging the whole pool; unfiltered choice lost up to 17.45 percentage points.
- On retrospective mixed-generator pools, a zero-inference-cost rule — prefer the generator with the best public pass rate — recovers **61–75%** of the judge's gain; judges keep only a paired advantage of about 3–4 points over that rule.

## Technical Approach

The study is deliberately prospective (candidates generated and judged before hidden-test scoring) to avoid look-ahead bias, with retrospective mixed-generator pools added to test generator-prior effects. The comparison ladder — uniform choice → public-passer filter → generator-prior rule → LM judge — attributes each incremental gain precisely. Time-limit sensitivity is checked because contest judging depends on runtime behavior at the boundary.

## Results

- Judge lift: ~74% → 78% acceptance (1,057 problems with a public passer).
- Acceptance choice within mixed pools: 87–97% (judge) vs. 56–67% (uniform).
- Unfiltered judging loses up to 17.45 pp relative to filtering first.
- Generator-prior rule recovers 61–75% of judge gain at zero model calls; residual judge advantage ≈ 3–4 pp.

## Relevance to Our Domain

This KB covers LLM evaluation and coding-agent benchmarking extensively (SWE-Bench Pro, code-judge notes, verifier studies). The practical takeaway is a pipeline recipe: **filter candidates on public tests before spending inference on judging**, and always read a judge's reported gain next to the pool's remaining ambiguity — a 4-point lift on pools with little choice is near the noise floor of the protocol. It also quantifies when generator identity alone (a free prior) substitutes for expensive judgment.

## References

- Paper: https://arxiv.org/abs/2612.05399
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.05399
- Authors: Taleb Alhajji, Yonghong He
