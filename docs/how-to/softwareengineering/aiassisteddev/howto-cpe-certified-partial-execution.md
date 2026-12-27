---
title: 'CPE: Certified Partial Execution for Consensus-Based Program Selection'
diataxis: How-to Guide
domain: software-engineering
topic: ai-assisted-dev
source: arXiv (2612.40978)
source_url: https://arxiv.org/abs/2612.40978
date: '2026-12-24'
keywords:
- knowledge-base
- ai-assisted-dev
- software-engineering
- how-to
---
# CPE: Certified Partial Execution for Consensus-Based Program Selection

## Overview
Certified Partial Execution (CPE) reduces the cost of choosing a program from language-model samples without changing the final choice or the complete test record produced by exhaustive evaluation. It uses observed test outcomes to bound the scores of candidates whose tests are still unfinished, and stops as soon as the remaining unknown outcomes cannot alter the result.

## Problem Statement
Selecting among generated programs can require thousands of test executions. Waiting for every outcome is expensive, but simply stopping after partial feedback can change the selected candidate or leave an incomplete verification record. CPE addresses this by making the stopping decision under explicit scoring and tie-breaking assumptions.

## Key Contribution
- A partition-based evaluator groups unfinished candidates by their observed outcomes.
- Tests are queried within selected blocks, and scores are bounded for both revealed and unrevealed result groups.
- Execution stops only when unknown outcomes cannot change the selected candidate or its complete record.
- The guarantees rely on fixed execution outcomes, a monotone numerical consensus score, and a fixed candidate-index tie rule.

## Procedure
1. Fix the consensus scoring rule and the candidate-index tie-breaking rule.
2. Execute tests in a selected block and group candidates by the outcomes observed so far.
3. Compute score bounds for revealed candidates and for groups whose tests remain unfinished.
4. Stop when the bounds certify that no unknown outcome can change the selected candidate or complete test record.
5. Otherwise, query another block and repeat until the certificate holds; compare the result with exhaustive evaluation.

## Results
- Across 77 historical development matrices, CPE reduces aggregate queries by 21.79% to 34.25% under four scoring rules while preserving each rule's exhaustive candidate and complete record in every run.
- In a 12-task comparison on HumanEval and MBPP using archived CodeGen/StarCoder candidates and the square-root consensus score, CPE reduces physical test executions by 26.0% and aggregate verification wall time by 23.6%.
- All 24 runs match the checked reference outputs; measurements include selection and execution overheads under a common four-worker backend.

## Relevance to Our Domain
CPE is relevant to AI-assisted development and verification pipelines that generate many candidate patches. It offers a concrete way to reduce test execution cost while retaining an auditable, exhaustive-equivalent selection record, provided the scoring assumptions are respected.

## References
- Paper: https://arxiv.org/abs/2612.40978
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.40978?fields=title,citationCount,year (citation check unavailable during this run)
