---
title: Should LLM Agents Override a Strong Intrusion Detector? Measuring Corrections
  and Harms
diataxis: Explanation
domain: security-privacy
topic: detection
source: 'arXiv: Should LLM Agents Override a Strong Intrusion Detector? Measuring
  Corrections (arXiv:2612.06885)'
source_url: https://arxiv.org/abs/2612.06885
date: 2026-12-07
keywords:
- knowledge-base
- detection
- security-privacy
- explanations
---
# Should LLM Agents Override a Strong Intrusion Detector? Measuring Corrections and Harms

## Overview
This paper asks a deceptively simple question that most "LLM for security" work skips: when you already have a near-perfect intrusion detector, does putting an LLM agent on top of it — with tool access and the power to override decisions — actually help? The answer, measured on a standard network-traffic benchmark, is no: the agentic reviewer made things substantially worse. It also introduces an evaluation discipline that counts what the AI *fixes* and what it *breaks* separately.

## Problem Statement
LLM agents are increasingly deployed in cybersecurity workflows, but their marginal value over a strong classical ML baseline is rarely quantified. Adding "agentic" capability (tools, explanations, decision-review authority) is usually assumed to improve outcomes. There was no framework for measuring both the corrections an AI reviewer makes and the new errors it introduces against a fixed, high-accuracy detector.

## Key Contribution
- A head-to-head study on the CICIDS2017 dataset (2,830,743 network flows): five classical ML models were trained and compared; XGBoost was the best, reaching **99.9341% accuracy** on 424,612 test flows.
- Two LLM-based reviewers — a standard LLM and a tool-assisted Agentic AI, both built on Qwen3-4B — were asked to review 97 confidence-stratified test cases against the XGBoost decisions:
  - The **standard LLM reproduced all XGBoost decisions** (it never disagreed).
  - The **Agentic AI changed 18 decisions, correcting only 2 genuine errors while introducing 16 new ones**. Accuracy on the reviewed subset fell from **82.47% to 68.04%**, and false positives grew from 4 to 18.
- An **evaluation framework that measures benefits and harms of AI-based decision review separately**, instead of reporting only aggregate accuracy.

## Technical Approach
The methodology has three layers: (1) establish a strong classical baseline by training five ML models on CICIDS2017 and selecting the best (XGBoost); (2) construct a confidence-stratified review set of 97 cases where an "expert reviewer" would plausibly add value; (3) compare decision reproduction, corrections, and newly introduced errors across three reviewer types (XGBoost itself, plain Qwen3-4B, tool-assisted agentic Qwen3-4B). The harm-aware metric decomposition (corrected errors vs. introduced errors, FP delta) is the reusable artifact.

## Results
- Tool access plus explanatory capability **degraded** detection: −14.4 accuracy points on the review subset and a 4.5× increase in false positives.
- A small 4B LLM without tools defaulted to deferring to the detector entirely (100% agreement), which was the safer — though passive — behaviour.
- Conclusion stated by the authors: additional tools and explanations **do not necessarily improve** intrusion detection when the underlying detector is already strong.

## Relevance to Our Domain
- Directly relevant to AI-augmented SOC / NDR pipelines: an LLM "reviewer" is not free — it can silently degrade a well-tuned detector, so any agent in the decision path must be gated by a corrections-vs-harms measurement like this one.
- Reinforces a KB theme (see [[explanation-llm-triage-ndr-reward-hacking-evasion]]): LLM agents in security need adversarial evaluation against strong non-LLM baselines, not demo-level validation.
- The confidence-stratified review-set design is a practical pattern for evaluating any "human-in-the-loop replaced by LLM" proposal.

## References
- Paper: https://arxiv.org/abs/2612.06885 (v1, submitted 2026-12-04; accepted at PSBD 2026, in conjunction with the 2026 IEEE International Conference on Big Data)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.06885?fields=citationCount,year
- Related in vault: [[explanation-llm-triage-ndr-reward-hacking-evasion]], [[explanation-halluvision-llm-hallucination-cti]]
