---
title: CRISP — Validity Criteria That Make CoT Faithfulness Interventions Interpretable
diataxis: How-to Guide
domain: ai-machine-learning
topic: interpretability
source: 'arXiv: CRISP — Validity Criteria That Make CoT Faithfulness Interventions
  Interpretable (arXiv:2612.29399)'
source_url: https://arxiv.org/abs/2612.29399
date: 2026-12-19
keywords:
- knowledge-base
- interpretability
- ai-machine-learning
- how-to
---
# CRISP: Validity Criteria for Intervention-Based Chain-of-Thought Faithfulness

## Overview
Arasteh, Maier and Truhn (ICLR 2027) tackle a quiet methodological crisis in CoT faithfulness research: intervention studies (edit the reasoning chain, see if the answer flips) routinely report numbers that are not interpretable, because two silent assumptions go untested. CRISP adds two cheap, principled validity gates — replay validity and intervention validity — that a study can run before trusting its own faithfulness measurements.

## Problem Statement
Counterfactual CoT interventions assume (1) teacher-forced replay of the model's *unmodified* chain reproduces the answer the model would freely generate, and (2) the perturbation actually changes what the chain implies. Most published faithfulness work tests neither, so measured "answer-change" rates conflate genuine unfaithfulness with harness artifacts.

## How-to Procedure
1. **Generate matched pairs**: one generator writes a semantics-preserving *control* rewrite and a targeted *semantic perturbation* of the original chain, matched in length and style.
2. **Compute the control-normalized score**: ratio of (accuracy drop under perturbation) to (control accuracy above chance) — bounded references at 0 and 1, no separate baseline needed.
3. **Gate 1 — Replay validity**: teacher-force the unmodified chain; it must reproduce the model's free-generation answer. If not, the faithfulness number is uninterpretable.
4. **Gate 2 — Intervention validity**: an independent evaluator must show the perturbation lowers answer recoverability from the chain itself.
5. **Budget check**: if replay fails, re-decode with a larger answer budget — failure often indicates truncation, not unfaithfulness.
Cost: one extra teacher-forced condition plus 3 evaluator calls per checked item.

## Results
- Across 15 models × 9 benchmarks at a 128-token answer budget, 30/135 model-benchmark pairs failed replay validity and 26 more failed intervention validity — i.e., a third of the study space produced uninterpretable numbers under naive settings.
- Re-decoding 22 failing pairs at a 4,096-token budget: all 22 passed replay validity, proving the gate detects too-small answer budgets (truncation baseline was negative on 6 failing pairs).
- Pairs passing both gates showed perturbation changing the recoverable answer on 55% of items (effect 0.746) vs 28% (0.605) on pairs failing intervention validity — the gates separate real signal from noise.

## Why This Matters
If you run or consume CoT faithfulness evaluations (increasingly used as oversight evidence for reasoning models), unvalidated counterfactual numbers are near-meaningless. CRISP gives a minimal, standard audit protocol. It pairs naturally with findings that RL-trained biases evade CoT and white-box monitors: monitor *validity checks* must precede monitor *conclusions*.

## References
- Paper: https://arxiv.org/abs/2612.29399 (accepted at ICLR 2027)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.29399?fields=title,citationCount,year
- Related: [[explanation-rl-llm-judge-motivated-reasoning-monitor-blindspots]] (monitors missing RL-learned bias)
