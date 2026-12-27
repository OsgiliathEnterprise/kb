---
title: 'Spec Decay in OpenSpec: An Empirical Study of Spec-Code Contradictions'
diataxis: Explanation
domain: software-engineering
topic: ai-assisted-dev
source: arXiv
source_url: https://arxiv.org/abs/2612.40537
date: 2026-12-24
keywords:
- knowledge-base
- ai-assisted-dev
- software-engineering
- explanations
---
# Spec Decay in OpenSpec: An Empirical Study of Spec-Code Contradictions

## Overview
This empirical study measures “spec decay” in spec-driven development: code and tests can change while the scenario describing intended behavior remains stale. The authors analyze 257 OpenSpec repositories written in Python, Java, and TypeScript and follow scenario–test pairs through commit history.

## Problem Statement
In specification-driven agent workflows, a passing test does not prove that the specification remains correct. Later edits can change expected behavior without updating the scenario, and a contradiction may remain undetected for months.

## Key Contribution
- A method for linking specification scenarios to tests written in the same OpenSpec change.
- Two contradiction analyses: later test edits and rerunning the original test against later code.
- A three-model LLM jury with majority verdicts, placebo controls, manual validation, and Kaplan–Meier tracking of scenario updates.

## Technical Approach
For each candidate pair, the jury sees the scenario and the relevant commit or test failure and decides whether the change contradicts the scenario. For code contradictions, the original test is rerun on later versions of the code under test. The study tracks whether the scenario is later rewritten or deleted, and manually checks samples of the jury’s reported contradictions.

## Results
- In Python and TypeScript, the jury reports scenario–test contradictions in 10.1% of 2,258 pairs with a later test edit.
- At the data cutoff, scenario–code contradictions are reported in 7.7% of 981 checked scenarios; no scenario–test contradictions are reported for Java.
- Manual review confirms an estimated 61% of scenario–test and 53% of scenario–code contradictions.
- Of pairs with a scenario–test contradiction, 69.8% still had an unchanged scenario at the cutoff.
- The authors recommend linking scenarios to their tests and updating or removing a contradicted scenario in the same commit as the contradictory change.

## Relevance to Our Domain
This is a reference for evaluating specification-driven coding agents and for designing consistency checks between requirements, tests, and implementation. The results are limited to the studied open-source OpenSpec repositories and should not be generalized automatically to other specification tools.

## References
- Paper: https://arxiv.org/abs/2612.40537
- HTML: https://arxiv.org/html/2612.40537
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.40537?fields=title,citationCount,year (citationCount 0 at check)
