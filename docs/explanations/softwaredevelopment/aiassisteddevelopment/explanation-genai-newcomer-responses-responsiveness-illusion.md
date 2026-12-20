---
title: Responses to Newcomers amid the Rise of Generative AI — The Responsiveness
  Illusion in Open Source
diataxis: Explanation
domain: software-development
topic: ai-assisted-development
source: arXiv (2612.28893)
source_url: https://arxiv.org/abs/2612.28893
date: 2026-12-20
keywords:
- knowledge-base
- ai-assisted-development
- software-development
- explanations
---
# Responses to Newcomers amid the Rise of Generative AI

## Overview
The response a newcomer gets on their first pull request is a well-known predictor of whether they ever contribute again — and those responses are increasingly written by GenAI review bots rather than humans. Analyzing **266,584 newcomers' first PRs across 718 GitHub repositories** (baseline Jan 2023–Jul 2024 vs. recent Jan 2025–Jul 2026, with 1,018,907 responses within 31 days classified by responder type and support content), this paper documents a **responsiveness illusion**: aggregate response rates look healthy while the human responses that actually drive retention quietly disappear.

## Problem Statement
Projects and platforms measure responsiveness (did the PR get any review?) as a community-health signal. GenAI reviewers inflate that aggregate signal, potentially masking a structural loss of the human engagement prior research ties to newcomer retention.

## Key Contribution
- **Reach shifted from humans to machines with no aggregate change**: newcomers receiving *any* response stayed flat (88.0 % → 87.4 %), but newcomers receiving a *human* response fell from **74.8 % to 64.3 %**.
- **GenAI reviewers are technically stronger but socially empty**: GenAI reviewers provided technical support to 69.8 % of the newcomers they answered vs. 58.5 % for humans, but social support in only **5.6 %** of cases.
- **Only human responses predict return contributions**: newcomers who got a human response opened subsequent PRs at **1.90×** the rate of those who didn't. When no human responded at all, a GenAI response showed **no association** with subsequent PRs; likewise GenAI technical support showed no association even where human technical support did.
- The human-response effect persists even for newcomers whose first PR was itself produced with a **coding agent**.

## Method
Longitudinal cohort comparison across two periods; responses coded by responder type (human vs GenAI) and by support type (technical vs social); subsequent PRs opened in the same repository within 12 weeks linked back to the responses received beforehand.

## Results
The headline finding is the decoupling of measured responsiveness from effective responsiveness: stable topline response coverage, −10.5 points of human reach, and no retention signal from GenAI-only interactions.

## Relevance to Our Domain
For our AI-Assisted Development and platform-engineering coverage: teams adopting AI review bots on internal repos should track *human* response reach as a separate adoption metric — the topline "PRs reviewed" KPI can stay green while contributor pipeline health degrades. Directly informs our DX-metrics and onboarding notes on AI-augmented workflows.

## References
- Paper: https://arxiv.org/abs/2612.28893 (Xiaobo Lv; Jierui Zhang; Liang Wang; Xianping Tao)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.28893
- Related: [[explanation-knowledge-debt-agentic-software-evolution]], [[how-to-ai-assisted-code-review]]
