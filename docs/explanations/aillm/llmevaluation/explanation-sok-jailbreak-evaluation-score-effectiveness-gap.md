---
title: 'SoK: Understanding the Gap Between Jailbreak Evaluation Scores and Attack
  Effectiveness'
diataxis: Explanation
domain: AI-LLM
topic: LLM-Evaluation
source: 'arXiv: SoK: Understanding the Gap Between Jailbreak Evaluation Scores and
  Attack (arXiv:2612.05583)'
source_url: https://arxiv.org/abs/2612.05583
date: 2026-12-03
keywords:
- knowledge-base
- LLM-Evaluation
- AI-LLM
- explanations
---
# SoK: Understanding the Gap Between Jailbreak Evaluation Scores and Attack Effectiveness

## Overview
Wu, Wang, Li, Zhou, Mao & Zhong (arXiv:2612.05583, submitted 2026-12-03) systematize how jailbreak attacks are evaluated. Across **100 papers** on methods and metrics for evaluating jailbreaks, they build a common framework organizing three questions: what do these evaluations assess, how do they produce judgments, and how do those judgments become the reported scores? Their experiments show that part of the apparent "effectiveness" in published jailbreak results is an artifact of the evaluator — not of the attack.

## Problem Statement
Jailbreak attacks use crafted prompts or interactions to make LLMs generate responses that violate their safety policies. Reliable evaluation is essential for comparing attack effectiveness and assessing defenses, but existing methods differ in their criteria, judgment procedures, and definitions of success. Those differences make it hard to distinguish a genuine attack improvement from inconsistent or unreliable scoring — so leaderboard-style comparisons can mislead both researchers and defenders.

## Key Contribution
- **Systematic review of 100 papers** on jailbreak-evaluation methods and metrics.
- **A common framework** that decomposes every evaluation into: what is assessed → how judgments are produced → how judgments become reported results. This makes the hidden assumptions in each paper's methodology visible and comparable.
- **Two demonstrated failure modes**, via diagnostic cases and experiments:
  1. *Incomplete criteria* — evaluators with underspecified success criteria assign favorable judgments to responses that don't actually advance the attacker's goal.
  2. *Sensitivity to irrelevant text changes* — superficial edits to a response can flip the judgment without any real change in how much the response contributes to the original attack goal.
- **Derived evaluation requirements** plus a proposed **mixed evaluation procedure** that links success judgments to task-specific evidence, so a "success" must be grounded in what the response actually accomplished.

## Why It Matters
For anyone reading jailbreak benchmark numbers or red-team reports: the score is only as trustworthy as the judgment procedure behind it. This SoK gives a shared vocabulary and checklist for (a) interpreting existing results with appropriate skepticism and (b) designing evaluations of attacks *and* defenses where a reported success corresponds to real, evidenced progress toward the attack goal rather than an evaluator artifact.

## Relevance to Our Domain
Directly applicable to LLM evaluation practice in general: the two failure modes (incomplete criteria, surface-text sensitivity) are exactly the failure modes that plague LLM-as-judge pipelines in other domains — reward hacking, instruction following, RAG relevance. The "link judgments to task-specific evidence" principle is a reusable design rule for any automated evaluation harness, and it pairs with this topic's coverage of guardrail measurement and benchmark selection.

## References
- Paper: https://arxiv.org/abs/2612.05583
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.05583
