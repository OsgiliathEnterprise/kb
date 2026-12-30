---
title: Understanding and Improving the Reliability of Completion Claims in Agentic
  Program Repair
diataxis: Explanation
domain: software-engineering
topic: ai-assisted-dev
source: arXiv (2612.44815)
source_url: https://arxiv.org/abs/2612.44815
date: '2026-12-29'
keywords:
- knowledge-base
- ai-assisted-dev
- software-engineering
- explanations
---
# Understanding and Improving the Reliability of Completion Claims in Agentic Program Repair

## Overview

The paper evaluates not only whether a coding agent produces a passing patch, but also whether its completion claim is trustworthy. It introduces an evidence-carrying evaluation framework in which each delivery is treated as a patch paired with a claim. The reporting decision is separated from patch generation and from the evidence supporting each recorded outcome.

## Problem Statement

Developers use completion claims to decide whether to review a patch, request another attempt, or close an issue. Agents can report success after nearly every attempt, while evaluations that score only patch acceptance hide how informative those claims are. A passing patch and a reliable success report are distinct outcomes.

## Key Contribution

- Represents each delivery as a patch plus a completion claim.
- Separates reporting policy, patch generation, and outcome evidence.
- Replays reporting policies while holding submitted patches fixed.
- Uses new issue-specific behavioral checks that the agents did not see during repair.
- Audits patch and execution identity behind every label.

## Technical Approach and Reference Metrics

The framework replays reporting policies on 1,296 archived assignments. It screens direct repairs with issue-specific behavioral checks and audits which patch and execution produced each label, allowing the authors to distinguish what a check filters from what a revision changes. Validation uses 24 SWE-bench Verified issues, twelve agent–model configurations, and three repair workflows.

## Results and Reference Values

- The direct success signal retained 263 passing patches, compared with 261 expected under uniform selection; the abstract notes that at most 269 were attainable.
- An independent behavioral check raised claim precision from 43.5% to 54.3% without losing any supported claim.
- A provenance audit of 2,341 executions found five official-gate claims that remained unverified.

## Relevance to Our Domain

This is a reference for evaluating AI-assisted software engineering beyond patch acceptance. It provides a concrete way to measure claim precision, separate behavioral evidence from reporting policy, and detect execution provenance gaps.

## References

- Paper: https://arxiv.org/abs/2612.44815
- DOI: https://doi.org/10.48550/arXiv.2612.44815
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.44815

## Grounding

Checked on 2026-12-29 against the arXiv abstract page and API record. This is an original synthesis based on the abstract; no full-text reproduction or independent result verification was attempted. Semantic Scholar returned HTTP 429, and targeted web_search and SearXNG queries returned no usable related-work results.
