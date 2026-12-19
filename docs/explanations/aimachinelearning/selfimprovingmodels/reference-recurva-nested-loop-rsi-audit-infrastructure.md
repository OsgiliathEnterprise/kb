---
title: Recurva — Audit Infrastructure for Recursive Self-Improvement Experiments
diataxis: Explanation
domain: ai-machine-learning
topic: self-improving-models
source: 'arXiv: Recurva (arXiv:2612.29132)'
source_url: https://arxiv.org/abs/2612.29132
date: 2026-12-18
keywords:
- knowledge-base
- self-improving-models
- ai-machine-learning
- explanations
---
# Recurva — Separating Search, Evaluation, Memory and Versioning in RSI Runs

## Overview
Recurva is an infrastructure for running and auditing **recursive self-improvement (RSI)** experiments. It decomposes self-improvement into nested loops — an inner loop proposing candidate improvements, an outer loop validating and accepting them — and attaches every candidate to a persistent artifact lineage. Its distinguishing feature is a set of audit mechanisms designed to answer the question most RSI papers dodge: did the system actually improve, or did the evaluation drift?

## Problem Statement
RSI claims are hard to trust: search, evaluation and memory are usually entangled, so apparent improvement can come from evaluation leakage, memorized answers, or a prior checkpoint doing the real work. There was no runtime that makes each contribution auditable and separable.

## Key Contribution
- Runtime protocol that cleanly separates four concerns: **search** (candidate generation), **evaluation**, **memory**, and **versioning** of artifacts.
- Artifact-lineage binding: each candidate improvement is traceable to its parents, inputs and evaluation evidence.
- Three audit mechanisms: **(1) validation monotonicity** (accepted scores must not regress under fixed evaluation), **(2) memory ablation** (remove persistent state and re-measure its contribution), **(3) restart-without-self counterfactual** (restart without accumulated artifacts to separate prior improvements from in-session gains).

## Technical Approach
The inner loop runs an LLM-based proposer over a candidate pool; the outer loop gates acceptance through immutable evaluators and records everything in a versioned store. Ablations are first-class operations: the same run can be replayed with memory disabled or with a "no-self" restart, attributing score deltas to specific mechanisms. Demonstrated on SWE-bench-style repository repair tasks.

## Results
Presented as infrastructure with worked audits on repo-repair tasks rather than a headline benchmark number; the value claim is attribution — the three mechanisms expose gains that would otherwise be credited to self-improvement but actually come from memory or prior state.

## Relevance to Our Domain
Direct companion to the KB's self-improving-models line (Self-Evolving Agents, Reckless Self-Improvement, Evolutionary Weight Space): gives concrete audit primitives we can demand of any self-improving pipeline we deploy — especially memory ablation and no-self restarts before trusting an agent's "learning" claims.

## References
- Paper: https://arxiv.org/abs/2612.29132
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.29132
- Related: explanation-self-evolving-agents-parallel-semantic-verification.md, explanation-reckless-self-improvement-code-clones.md, explanation-evoselfup-continual-self-evolution.md
