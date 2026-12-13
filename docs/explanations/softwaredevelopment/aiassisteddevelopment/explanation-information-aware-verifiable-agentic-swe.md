---
title: Toward Information-Aware and Verifiable Agentic Systems for Software Engineering
diataxis: Explanation
domain: software-development
topic: ai-assisted-development
source: 'arXiv: Toward Information-Aware and Verifiable Agentic Systems for Software
  Engineering (arXiv:2612.03971)'
source_url: https://arxiv.org/abs/2612.03971
date: 2026-12-03
keywords:
- knowledge-base
- ai-assisted-development
- software-development
- explanations
---
# Toward Information-Aware and Verifiable Agentic Systems for Software Engineering

## Overview

Agentic AI offers opportunities to automate activities across the software development life cycle, yet industrial adoption remains early. This paper reports the empirical foundation of a PhD research program: a completed systematic literature review of **92 studies** plus an interview study with **16 practitioners from 12 companies**. The findings identify two interdependent dimensions underlying adoption barriers — **access to the information needed to perform a task**, and the **ability to verify the resulting work**. Building on this, an ongoing case study at a "Software Center" company investigates a generic agentic architecture configured through task descriptions, available information, and assessment criteria.

## Problem Statement

Industrial adoption of agentic AI in the SDLC is stalled by two coupled problems:

1. **Information access** — agents do not reliably reach the context, data, and constraints they need to do a task well.
2. **Verifiability** — even when an agent produces work, there is little ability to verify that work against traceable evidence.

The paper argues these are interdependent: without the right information you cannot produce verifiable output, and without a way to verify output you cannot trust enough to expand autonomy.

## Key Contribution

- An **empirical foundation**: SLR of 92 studies + practitioner interviews (16 people, 12 companies).
- Identification of two interdependent adoption-barrier dimensions: **information access** and **verifiability**.
- A **generic agentic architecture** parameterized by task descriptions, available information, and assessment criteria.
- A research agenda for **operational self-awareness** (agents track their own context, actions, and limitations) and **self-verifiability** (agents assess their outputs against traceable evidence), explicitly going *beyond* executable checks.
- An initial case-study application: **modularization assessment**, which combines source-based analysis with architectural judgments for which executable verification is insufficient.

## Technical Approach

The generic agentic architecture is configured per task by three inputs — the task description, the information made available, and the assessment criteria. The intended capabilities are (a) *self-awareness*, where the agent keeps track of its context, actions, and limitations, and (b) *self-verifiability*, where it assesses outputs against traceable evidence rather than relying solely on tests or compilers. The modularization-assessment case study is chosen precisely because it mixes executable analysis with judgment calls that no test can fully confirm — a stress test for verification beyond executable checks.

## Results

This is a position/foundations paper. The concrete results are the SLR findings and interview themes (the two-dimension barrier model); the case study is ongoing, with planned studies on verification beyond executable checks and on transferring these methods across different software-engineering tasks.

## Relevance to Our Domain

The "information access + verifiability" framing is a useful lens for *why* agentic SWE tools stall in production — it reframes adoption as an evidence problem rather than purely a model-capability problem. The self-awareness / self-verifiability capabilities are concrete, trackable design goals that complement the KB's notes on coding-agent failure modes and verification gaps. Worth pairing with the ReproBoundary benchmark note (which quantifies how often agents actually succeed at execution).

## References

- Paper: https://arxiv.org/abs/2612.03971 (cs.SE — Apostolou, Olsson, Bosch)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.03971
- Related: `reference-reproboundary-coding-agent-paper-reproduction.md`, `explanation-where-the-tokens-go-software-thermodynamics.md`
