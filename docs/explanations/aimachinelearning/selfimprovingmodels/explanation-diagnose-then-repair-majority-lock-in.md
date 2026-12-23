---
title: 'One Label to Identify, Not to Supervise: Escaping Majority Lock-in in Label-Free
  Self-Improvement'
diataxis: Explanation
domain: ai-machine-learning
topic: self-improving-models
source: 'arXiv: One Label to Identify, Not to Supervise: Escaping Majority Lock-in
  in Label-Free Self-Improvement (arXiv:2612.37014)'
source_url: https://arxiv.org/abs/2612.37014
date: 2026-12-23
keywords:
- knowledge-base
- self-improving-models
- ai-machine-learning
- explanations
---
# Diagnose-Then-Repair — Escaping Majority Lock-in

## Overview

Label-free self-improvement rewards agreement with the model itself. That fails when the model's majority is systematically wrong: the reward then reinforces the error. Diagnose-Then-Repair (DTR) shows how a **single label can identify the correct procedure without being used as supervision for every problem**.

## Problem Statement

Consider a model that counts both ends of every date interval. Its majority answer is wrong, and self-agreement reward makes that answer more likely. More generally, the paper argues that no reward computed solely from the model can correct such errors in all cases.

## Key Contribution

- Distinguishes spending a label to **identify** a correct procedure from spending labels to **supervise** each problem.
- Introduces Diagnose-Then-Repair: identify a correct candidate procedure, then use that procedure's answer as the reward for every problem.
- Supports procedures written by the model itself, not only human-supplied procedures.
- Provides a pre-registered study of majority lock-in and comparisons with voting, pure RLVR, and CoVerRL.

## Technical Approach

DTR has two stages:

1. **Diagnose:** use the one label to determine which candidate procedure is correct.
2. **Repair:** apply that procedure across problems and reward with its answer. Once identification succeeds, the procedure supplies ground-truth answers without requiring one label per problem.

The paper also tests using the same label directly as supervision and a vote corrected by a constant offset to isolate what makes DTR work.

## Results

- In a pre-registered study of **14 model-task cells** with a wrong majority explained by a nameable procedure, voting stayed wrong on **all 14**, while DTR escaped on **all 14**, with accuracy above **0.97**.
- Using the same label as supervision, with or without voting, did not escape.
- A vote shifted by the revealed offset matched DTR for constant-shift errors, but not for problem-dependent errors.
- With model-written procedures, DTR escaped on **6 of 7** previously reported error cells; pure RLVR on exactly the problems DTR labelled escaped on **none**.
- Without any label, DTR also outperformed CoVerRL, a method designed against this trap.

## Relevance to Our Domain

This note clarifies a fundamental distinction for self-improving models: identification supervision and dense outcome supervision are different uses of the same label. It is relevant to RLVR, voting-based self-improvement, and systematic-error analysis.

## References

- Paper: https://arxiv.org/abs/2612.37014
- Pre-registered study: https://osf.io/7e8gw
- Data and code: https://osf.io/6bnz5
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.37014
