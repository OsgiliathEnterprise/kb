---
title: 'Polyphony: Recursive Self-Improvement for Agent Red-Teaming'
diataxis: How-to Guide
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: Polyphony: Recursive Self-Improvement for Agent Red-Teaming (arXiv:2612.44660)'
source_url: https://arxiv.org/abs/2612.44660
date: 2026-12-28
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- how-to
---
# Polyphony: Recursive Self-Improvement for Agent Red-Teaming

## Overview
Polyphony is a recursive self-improvement framework for red-teaming agents in interactive environments. It evolves both the agent's runtime harness and its strategies using execution-grounded feedback, while separating local exploration from the integration of improvements.

## Problem Statement
A red-team system can accumulate successful tests without producing one reproducible program that combines them. In stateful environments, a safety failure can also change the system and cause tangible harm. Scaling therefore requires more than collecting individual attack examples: the harness itself must evolve without unstable accumulation or execution faults.

## Key Contribution
- Co-evolves runtime harness and attack strategies.
- Uses environment feedback grounded in actual execution.
- Decouples per-case exploration from asynchronous integration.
- Addresses scaling bottlenecks by changing how strategies are loaded and invoked.

## Technical Approach and Procedure
1. Let per-case trainers develop local edits under coverage-first scheduling.
2. Use an asynchronous integrator to merge those edits with optimistic checks and closed-loop repair.
3. Feed execution outcomes back into further harness and strategy evolution.
4. When strategy accumulation or harness faults create scaling bottlenecks, replace eager instruction loading with lightweight routing and on-demand loading.
5. Freeze the resulting red-team agent and evaluate it on held-out tasks and an unseen agent framework.

## Results
Training used 512 red-teaming tasks. On 192 held-out test tasks, attack success increased from 74.9% to 91.6% while message count fell by 34.1%. Zero-shot transfer to an unseen framework increased success from 71.9% to 79.6%, according to the abstract.

## Relevance to Our Domain
Polyphony illustrates how recursive self-improvement can be applied to agent security evaluation while explicitly managing harness evolution and integration. It is relevant to research on agent red-teaming, coverage-guided improvement, and the operational risks of autonomous self-modification.

## References
- Paper: https://arxiv.org/abs/2612.44660
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.44660

## Grounding
Checked on 2026-12-29 against the arXiv abstract page and API record. This is a high-level original synthesis, not an operational attack guide. Citation-impact lookup was unavailable, and targeted related-work web searches returned no usable results.
