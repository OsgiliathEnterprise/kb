---
title: 'Don''''t Over-Engineer It: AI Coding Agents Write Too Much Code, and a Short'
diataxis: Explanation
domain: developer-tools-practices
topic: ai-coding-agents
source: 'arXiv: Don''''t Over-Engineer It: AI Coding Agents Write Too Much Code, and
  a Short (arXiv:2612.04613)'
source_url: https://arxiv.org/abs/2612.04613
date: 2026-12-02
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- explanations
---
# Don't Over-Engineer It: AI Coding Agents Write Too Much Code, and a Short Prompt Reduces It

## Overview
Desai, Wu & Sengamedu (arXiv:2612.04613, submitted 2026-12-02; accepted at the AAAI-27 Workshop on Agentic Software Engineering) formalize a familiar coding-agent failure mode as **over-engineering**: functionally correct solutions padded with unrequested tests, documentation, refactoring, and defensive error handling. They introduce the Over-Engineering Score (OES), quantify the phenomenon across 14 public agents on SWE-bench Verified, and show that a short minimal-change system-prompt constraint cuts mean patch bloat by ~40% without hurting resolution rates.

## Problem Statement
Coding agents routinely deliver correct patches that are far larger than the task requires — adding test suites, docs, type annotations, error handling, and refactors nobody asked for. The consequences are concrete: noisier diffs, longer reviews, wider blast radius per change, and more input tokens consumed on subsequent turns. Before this work there was no standard metric for "how much extra did the agent write," so teams couldn't measure or compare the behavior.

## Key Contribution
- **Formalization + metric**: over-engineering is defined precisely, and the **Over-Engineering Score (OES)** — a family of metrics comparing the *size* and *location* of an agent's patch against the reference solution — gives it a quantitative yardstick.
- **Large-scale measurement**: 6,790 agent–task pairs from 14 public agents on SWE-bench Verified show over-engineering is pervasive: median OES ranges from 0.67× to 8.20× the reference size depending on the agent.
- **The "Goldilocks zone"**: patches in the 1–1.5× reference-size band have the highest resolution rate (59.6%), versus 34.8% for patches above 10× — an association that persists after controlling for task difficulty.
- **A cheap mitigation**: a short system-prompt constraint ("make the minimal change; don't add tests, documentation, type annotations, error handling, or refactoring unless asked") reduces mean OES by 40% across 14 models from 7 providers (13 of 14 models improved; median per-model reduction 43%).

## Technical Approach
OES compares an agent patch to the reference fix on two axes: how much code was added, and *where* — i.e., whether edits land in files the reference solution touches. The mitigation is deliberately minimal: one system-prompt sentence imposing a minimal-change discipline. Its mechanism is mostly **scope containment** — it stops the agent from editing files the reference fix doesn't touch. Excluding test files, the reduction drops to 14%, revealing that much of what agents add unprompted is unrequested test code.

## Results
- Median OES per agent: 0.67×–8.20× reference size (over-engineering is the norm, not the exception).
- Resolution by patch size: 59.6% at 1–1.5× reference vs 34.8% above 10× (difficulty-controlled association).
- Minimal-change prompt: mean OES −40% (13/14 models; median per-model −43%); input tokens per task cut by up to 42% for 13 of 14 models; mean OES also falls for every model on SWE-bench Multilingual and Pro.
- Resolution does **not** change significantly in aggregate on any benchmark — per-model effects go both ways. The constraint is a free lunch on diff size, not on correctness.

## Relevance to Our Domain
For teams operating coding agents in production, this is one of the highest-leverage prompt changes available: a single sentence that shrinks diffs by ~40% and cuts token spend without measurable quality loss. It also gives reviewers a quantitative concept (OES) for "how much did the agent add beyond the ask," which pairs naturally with review-bottleneck and delta-attribution concerns covered elsewhere in this topic. The Goldilocks-zone finding is a useful sanity check: if an agent's patches routinely run 5–10× the reference, expect resolution to suffer.

## References
- Paper: https://arxiv.org/abs/2612.04613
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.04613
- OpenReview: https://openreview.net/forum?id=uNKSiXRkfO
