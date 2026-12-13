---
title: 'The Elephant-Goldfish Model for software design review: what a fresh reviewer
  can see'
diataxis: How-to Guide
domain: software-development
topic: ai-assisted-development
source: 'arXiv: The Elephant-Goldfish Model for software design review: what a fresh
  reviewer (arXiv:2611.32668)'
source_url: https://arxiv.org/abs/2611.32668
date: 2026-11-28
keywords:
- knowledge-base
- ai-assisted-development
- software-development
- how-to
---
# Elephant-Goldfish Fresh-Reviewer Design Audit

## Overview
Google's Elephant-Goldfish Model asks *fresh* agents to review a design document without access to the conversation that produced it — testing whether a design stands on its own. This paper empirically separates what that choice does and does not detect, using 47 public design documents each seeded with nine defects plus a scripted drafting conversation. The headline nuance: a fresh reviewer who is shown the drafting conversation *as its own earlier exchange* catches omitted decisions far better than one with document access only — but for document-visible defects, the conversation makes no difference.

## Problem Statement
A design can be perfectly understandable and still specify the wrong system: the decisions that govern implementation often live in the discussion, not the document. Human reviewers suffer amnesia or over-familiarity; the question for AI-assisted review is which failure modes a context-free "goldfish" reviewer can and cannot catch.

## Procedure (protocol distilled from the study)
1. **Prepare the artifact pair**: the design document, plus the drafting conversation (chat/PR discussion) that produced it.
2. **Split your review objectives** — the study shows two distinct goals that need different setups:
   - *Reconstruction test* (can a new reader understand the design?) → reviewer sees document only.
   - *Decision-preservation test* (does the design encode the decisions that govern implementation?) → reviewer needs the conversation.
3. **For omission detection**, give the fresh agent the conversation framed as its own earlier exchange: it detected **94.8%** of omitted-decision instances vs **62.4%** with the document alone, and **98.3%** of violations of conversation-only requirements.
4. **For document-visible defects**, either mode works: recall was 87.5% (with conversation) vs 88.4% (without) — equivalent within the prespecified 15-point margin.
5. **Budget for multi-stage review cost**: the plugin's five-stage review took a geometric mean of **9.03 minutes vs 1.81** for a single fresh reviewer, with estimated recall *lower* under both judging procedures (distinguishable from zero under one). A generic-prompt comparison reproduced the pattern — so multi-stage pipelines are not automatically better than one good fresh pass.
6. **Calibrate your judges**: the study used three model judges calibrated on constructed controls — if you automate scoring, validate the scorer on known-answer controls first.

## Results
- Omitted decisions: 94.8% (conversation-conditioned fresh reviewer) vs 62.4% (document-only).
- Conversation-only requirement violations: 98.3% detected.
- Document-visible defects: no significant difference (87.5% vs 88.4%).
- Five-stage plugin: 5× slower and no better recall than a single fresh reviewer.

## Relevance to Our Domain
A ready-made procedure for AI-assisted design review in engineering workflows: don't feed the doc alone if you care about lost decisions — replay the decision conversation to a fresh agent, and skip heavyweight multi-agent pipelines in favour of one calibrated fresh pass. Complements the vault's code-review-rules and comprehension-gap notes.

## References
- Paper: https://arxiv.org/abs/2611.32668
- Related in vault: [[explanation-code-review-comments-to-reusable-rules]], [[explanation-comprehension-gap-llm-assisted-development]] (software-development/ai-assisted-development)
