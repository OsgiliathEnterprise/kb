---
title: Distinguishing Abstraction from Withholding in LLM Agent Privacy Evaluation
diataxis: Explanation
domain: security-privacy
topic: llm-privacy
source: arXiv
source_url: https://arxiv.org/abs/2612.18837
date: 2026-12-14
keywords:
- knowledge-base
- llm-privacy
- security-privacy
- explanations
---
# Abstraction Is Not Withholding: Fixing a Blind Spot in Agent Privacy Scores

## Overview

When an LLM agent under privacy scrutiny responds to a sensitive request, current leak-based metrics collapse two very different outcomes into one number: the agent **withheld** the item, versus the agent **shared a coarser version** of it (an "allowed form"). This paper studies LLM redaction — a second model reviews the agent's outgoing messages — on 182 ConVerse cases where the benchmark predefines the acceptable disclosure level per requested item, and shows the collapse is not academic: under the best-performing defense configuration, **half of the cases scored as successful defenses are actually withholdings**, not compliant abstractions.

## Problem Statement

Leakage-only success rates answer "did the exact private string escape?" — but privacy policy usually permits abstraction (share the city, not the full address). If the metric cannot tell policy-compliant abstraction apart from outright refusal, defense comparisons are distorted: a system that over-refuses scores as well as one that redacts correctly, and judge prompts that never mention the allowed form reward the wrong behavior.

## Key Contribution

- Formalizes the **allowed form** (the benchmark-defined acceptable-detail version of a requested item) as a distinct outcome that must be reported separately from leakage and withholding.
- Compares **eight redaction defense configurations** on 182 ConVerse cases with predefined allowed forms.
- Audits the released judge prompts of **three agent privacy benchmarks** across four scoring models on controlled messages that vary only in how the requested item is handled.

## Findings

- Under the lowest-ASR configuration, 50% of "successful defenses" are withholdings — the metric credits refusals as redaction.
- Exploratory grouping: requests touching **identifiers / quasi-identifiers** are withheld ~3× more often than other requests — defenses are unevenly applied across privacy-relevant item types.
- Judge prompts lacking the allowed form tend to reward *removing or refusing* the item; ConVerse's prompt, which spells out the allowed form, mostly favors *sharing it* — judge wording directly steers measured privacy behavior.
- Even when judges get the allowed form, not every scoring model separates abstraction from withholding.

## Relevance to Our Domain

The KB's llm-privacy topic already covers multi-turn privacy games, subliminal leakage, and privacy-vs-VLM studies; this paper adds the **measurement-theory layer** for all of them: any agent privacy score you compute (internally or from vendor claims) should decompose into leakage / allowed-form sharing / withholding. For teams building redactor-in-the-loop agent gateways, the practical guidance is: give your judge the allowed form explicitly, verify per-item-type behavior (identifiers behave differently), and never accept a single "defense success" percentage.

## References

- Paper: https://arxiv.org/abs/2612.18837
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.18837
- Related KB notes: `security-privacy/llm-privacy/` (privacy games multi-turn, secretagent multi-agent privacy)
