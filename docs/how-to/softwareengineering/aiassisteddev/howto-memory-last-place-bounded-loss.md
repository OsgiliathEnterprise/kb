---
title: 'Memory in the Last Place: Stored Records for Coding Agents with a Bounded
  Net Loss'
diataxis: How-to Guide
domain: software-engineering
topic: ai-assisted-dev
source: 'arXiv: Memory in the Last Place: Stored Records for Coding Agents with a
  Bounded Net Loss (arXiv:2612.41406)'
source_url: https://arxiv.org/abs/2612.41406
date: '2026-12-25'
keywords:
- knowledge-base
- ai-assisted-dev
- software-engineering
- how-to
---
# Memory in the Last Place: Stored Records for Coding Agents with a Bounded Net Loss

## Overview

The paper develops a last-place memory rule for LLM coding agents with a prepaid loss account. The agent normally works without memory. Only after all its attempts fail the tests does it receive one stored record in a clean context for a final attempt; that record is kept only if the attempt passes. A shared account covers the cost and worst-case harm of these last attempts until a person or hidden tests assess them.

## Problem Statement

Coding agents often retrieve records of earlier issues as memory, but an unsuitable record can make them fail tasks they would solve alone. Known guarantees for agents with memory often hold in expectation or with high probability rather than in every run. The paper seeks a rule that can add solutions within a preset loss limit without learning which records to trust.

## Key Contribution

- A last-place memory rule with a prepaid loss account.
- A rule that never replaces a solution which has passed the tests.
- Three properties proved for any record when assessments are correct, cost and harm are bounded, and issues do not affect one another.
- Offline evaluation on Qwen3.5-4B and Qwen2.5-1.5B using 274 faulty MBPP+ and 108 HumanEvalFix functions.

## Technical Approach

The LLM first works without memory. If all attempts fail the tests, one record is placed in a clean context for a last attempt and retained only when that attempt passes. Last attempts share an account whose budget covers cost and worst-case harm. While the budget lasts, the paper proves that even an oracle selector gains at most the cost of one per failed issue over making both attempts, apart from test errors. In every run, net loss from last attempts stays within the budget.

## Procedure

1. Run attempts without retrieving earlier records.
2. If all attempts fail the tests, place one record in a clean context for a last attempt.
3. Retain the record only if that attempt passes.
4. Charge the last attempt to the shared prepaid account and stop when the budget or the prescribed human/hidden-test assessment ends.

## Results

- On MBPP+, the larger LLM given constructed records with the repair gained a net 0.461 solved functions per failed one on another retry (95% CI: 0.346 to 0.576).
- Fault-only records gave the smaller LLM no significant gain.
- With incorrect patches mostly rejected by tests, loss against stopping was below 0.05, but against another retry it was 0.082.
- In 400 replayed streams from 16 HumanEvalFix functions with incorrect patches that passed tests, a budget of 5 held the larger LLM's maximum net loss to 4.0 functions, versus 30.8 without a budget.

## Relevance to Our Domain

This directly concerns AI-assisted development and coding-agent harnesses. It provides a concrete memory rule and loss-account evaluation for retries without unbounded context growth.

## References

- Paper: https://arxiv.org/abs/2612.41406
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.41406?fields=title,citationCount,year
