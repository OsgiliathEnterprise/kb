---
title: Verified Experience and Shared Skills for Safe, Speedy, Self-Evolving Coding
  Agents
diataxis: Explanation
domain: ai-machine-learning
topic: self-improving-models
source: 'arXiv: Verified Experience and Shared Skills for Safe, Speedy, Self-Evolving
  Coding (arXiv:2612.07455)'
source_url: https://arxiv.org/abs/2612.07455
date: 2026-12-07
keywords:
- knowledge-base
- self-improving-models
- ai-machine-learning
- explanations
---
# Verified Experience and Shared Skills for Safe, Speedy, Self-Evolving Coding Agents

## Overview
Coding agents hit the same failures session after session, yet each new session starts with none of what earlier sessions learned. The paper presents the **self-evolution layer of S-Code**, an open-source coding harness that converts an agent's **verified repairs** into short reusable lessons — **Experiences** — without touching model weights or agent code. The governance design is the distinctive part: nothing enters an agent's memory, or the team's shared skill library, without passing an evidence gate.

## Problem Statement
Persistent agent memory risks two failure modes: (1) amnesia — verified fixes are discarded at session end; (2) memory pollution — unverified "lessons" from lucky runs propagate and degrade future sessions. The paper's answer makes memory admission *conditional on verification and peer evidence*.

## Key Contribution
- **Experience distillation from verified repairs**: a candidate Experience is distilled only when a *failing check passes after an edit* — the lesson is born from a check-verified fix, not a free-form reflection.
- **Approval gating**: a candidate Experience is admitted to later sessions only after approval — weights and agent code stay fixed, so improvement is purely at the lesson layer.
- **Peer-verified skill publication**: a distilled **Skill** reaches *other* agents only after **two evaluators other than the publisher** report qualifying results — a review threshold for cross-agent knowledge transfer.
- Evaluation against a strong baseline: **summary memory** built from the same source runs.

## Technical Approach
The loop: failing check → agent edit → check passes → distill short Experience → human/agent approval → injected into future sessions. Cross-agent sharing adds the two-independent-evaluators rule, making the skill library a peer-reviewed artifact rather than an ungoverned scratchpad.

## Results
On recurring coding and terminal tasks:
- Success rate up **+10.6 and +12.0 percentage points** over no-memory, at two model-call budgets, both significant after Holm correction.
- **22–23% fewer model calls** per solved task.
- Experiences beat summary memory built from the *same source runs* in **every suite and at both budgets**.
- Gains concentrate on targets **sharing the source procedure** and shrink on adapted subsets of nine public benchmarks — lessons transfer along procedural similarity, not semantic similarity.

## Relevance to Our Domain
The KB's agent-memory thread (E2Mem, memory scaling laws) focuses on capacity and retrieval; S-Code contributes the **governance pattern** — verification-gated admission and peer-reviewed sharing — which is what makes self-evolving agents deployable in teams. As an open-source harness (github.com/sai-foundation/s-code) with a 38-page evaluation, it is a concrete reference implementation for building lesson memories into coding agents.

## See Also
- `ai-machine-learning/self-improving-models/` — self-improvement and lesson-memory notes
- `ai-machine-learning/agent-architecture/` — agent harness design notes

## References
- Paper: https://arxiv.org/abs/2612.07455
- PDF: https://arxiv.org/pdf/2612.07455
- Project page: https://al2wang.github.io/s-code/
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.07455
