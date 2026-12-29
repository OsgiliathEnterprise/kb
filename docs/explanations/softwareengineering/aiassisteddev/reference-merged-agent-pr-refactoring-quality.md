---
title: Merged, but Maintained? Refactoring and Code Quality in Agent-Authored Pull
  Requests
diataxis: Explanation
domain: software-engineering
topic: ai-assisted-dev
source: 'arXiv: Merged, but Maintained? Refactoring and Code Quality in Agent-Authored
  Pull Requests (arXiv:2612.42292)'
source_url: https://arxiv.org/abs/2612.42292
date: 2026-12-25
keywords:
- knowledge-base
- ai-assisted-dev
- software-engineering
- explanations
---
# Merged, but Maintained? Refactoring and Code Quality in Agent-Authored Pull Requests

## Overview
This empirical study compares refactoring behavior and maintainability signals in pull requests authored by coding agents and humans. Its main conclusion is that agent and human PRs differ more clearly in refactoring behavior than in most static maintainability measurements. Merge status alone therefore does not answer whether agent contributions remain easy to maintain.

## Problem Statement
Autonomous agents can submit pull requests to open-source repositories, but reviewers need evidence about refactoring scope, code smells, and post-merge evolution. A merged patch may pass review and still be followed by substantial subsequent change.

## Dataset and Method
- The collected dataset contains approximately 5 million GitHub pull requests authored by agents and humans.
- It covers ten agents, four programming languages, and repositories with varying popularity and domains.
- The analyzed stratified sample contains 321,986 merged PRs from humans and six high-activity agents.
- Analysis combines refactoring detectors, code-smell tools, static maintainability metrics, and two months of post-merge file evolution.

## Key Findings
- Agents typically refactor less frequently and with less diversity than humans, but their refactorings affect larger code regions.
- Merged agent-authored PRs show a higher prevalence of code smells, while median changes in most static maintainability metrics are minimal.
- Language and repository popularity show clearer differences than repository domain alone.
- Agent-introduced refactorings are generally retained at rates comparable to human refactorings.
- Files touched by agents receive more follow-up commits and show greater early volatility in some indicators.

## Reference Values for Review and Research
Useful review cues named by the paper are refactoring scope, smell changes, and follow-up activity. These are observational signals, not proof that an individual agent-authored patch is defective. The abstract also does not establish causality between agent authorship and maintainability outcomes.

## Relevance to Our Domain
The study provides a large-scale reference dataset and measurement approach for AI-assisted development. It supports reviewing agent contributions with both static and temporal evidence, rather than relying only on tests, merge status, or a single maintainability metric.

## References
- Paper: https://arxiv.org/abs/2612.42292
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.42292

## Grounding
Checked on 2026-12-29 against the arXiv abstract page and API record. Dataset counts and findings are author-reported. Citation-impact and related-work lookups were unavailable.
