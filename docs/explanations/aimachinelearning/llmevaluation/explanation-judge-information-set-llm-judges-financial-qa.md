---
title: 'What the Judge Sees Decides What It Measures: Checking Training Labels with
  LLM Judges on Verifiable Financial QA'
diataxis: Explanation
domain: ai-machine-learning
topic: llm-evaluation
source: 'arXiv: What the Judge Sees Decides What It Measures: Checking Training Labels
  with (arXiv:2612.04322)'
source_url: https://arxiv.org/abs/2612.04322
date: 2026-12-03
keywords:
- knowledge-base
- llm-evaluation
- ai-machine-learning
- explanations
---
# What the Judge Sees Decides What It Measures: Checking Training Labels with LLM Judges on Verifiable Financial QA

## Overview
LLM judges and model-agreement checks are increasingly used as cheap substitutes for answer keys — including for validating training labels. But what do these signals actually measure? Using 19,269 financial QA items whose reference answers can be verified by *executing the underlying calculations* (plus constructed wrong answers), this paper shows that **the judge's information set is part of the measurement protocol**: change what the judge sees and you change the construct it measures.

## Problem Statement
Agreement-based and judge-based label checks are attractive because they scale, yet their validity is rarely pinned down: a "determinacy" question may secretly discriminate correct from wrong answers; a unanimous model-vs-reference disagreement cannot be distinguished by agreement checks *by definition*. Without ground truth, it is unclear whether these signals measure what practitioners assume.

## Key Contribution
- A controlled study with **verifiable ground truth**: 19,269 financial QA items whose references are checkable by executing the calculations, plus constructed wrong answers; five LLM judges score answer support and question determinacy.
- Evidence that **visibility of the stated answer changes the measured construct**: when the reference answer is visible, a question intended to measure whether context determines a unique answer also discriminates correct from wrong — for the larger judges, its normalized wrong-answer discrimination reaches **94–99%** of the support question's. Rewording the instruction barely reduces this; hiding the answer eliminates pairwise discrimination by construction while preserving substantial variation in determinacy scores.
- On **unanimous model-reference disagreements**, each of four judges — including the generating model judging its own output — separates correct from disagreeing items better when scoring the *verified reference answer* (AUROC 0.64–0.75; 0.80–0.86 on FinQA) than when scoring the model's answer (0.49–0.62): a paired gap of **0.13–0.17**. Judges also side with the model against the reference on largely the same items.
- Core conclusion: **repeatability alone does not establish measurement validity.**

## Technical Approach
The design isolates the judge's input view as the experimental variable: the same questions are scored with and without the stated answer visible, and disagreements between models and verifiable references are scored on both sides (reference vs. model output) to see which side judges can actually discriminate. Because ground truth is execution-verifiable, "correct" is not itself a judgment call.

## Results
- Answer-visible determinacy questions behave almost like correctness checks (94–99% of the support question's discrimination on large judges).
- Hiding the answer restores construct separation but at the cost of pairwise discrimination — a deliberate trade-off to make when measuring determinacy vs. correctness.
- On disagreements, scoring the reference is reliably more informative than scoring the model output (AUROC gap 0.13–0.17), and self-judging does not escape the bias: judges side with the model against verified references on the same items.

## Relevance to Our Domain
A practical protocol for anyone using LLM judges as label checkers or evaluators:

1. Decide the construct (determinacy vs. correctness) **before** choosing what the judge sees.
2. Hide candidate answers when measuring determinacy; expect near-correctness behavior otherwise.
3. For model-vs-reference disagreements, score the *reference* — judges discriminate it better than the model's output.
4. Do not treat repeated agreement across judges as validity evidence.

Complements the KB's notes on LLM-judge limitations and bidirectional adversarial evaluation: here the confound is not judge bias per se but the judge's input view.

## References
- Paper: https://arxiv.org/abs/2612.04322
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.04322
