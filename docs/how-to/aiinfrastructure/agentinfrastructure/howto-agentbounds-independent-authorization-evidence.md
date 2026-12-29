---
title: 'Don''t Let the Agent Choose the Evidence: AgentBounds for Preventing Out-of-Scope
  Actions'
diataxis: How-to Guide
domain: ai-infrastructure
topic: agent-infrastructure
source: 'arXiv: Don''t Let the Agent Choose the Evidence: AgentBounds for Preventing
  Out-of-Scope Actions (2612.45306)'
source_url: https://arxiv.org/abs/2612.45306
date: '2026-12-29'
keywords:
- knowledge-base
- agent-infrastructure
- ai-infrastructure
- how-to
---
# Don't Let the Agent Choose the Evidence: AgentBounds

## Overview

AgentBounds is a model-agnostic, LLM-free intrusion detection and prevention system for runtime agent authorization. It combines independent evidence acquisition, task-conditioned authorization and uncertainty-aware enforcement. The central design choice is that the agent must not select the evidence on which its own permission decisions rely.

## Problem Statement

A tool call can be permitted at the capability level while still violating task-specific authorization constraints. This can happen through adversarial manipulation or spontaneous agent overreach. Runtime guards that depend on incomplete or selectively surfaced evidence chosen by the agent may allow unauthorized actions even when the enforcement logic itself is correctly specified.

## Key Contribution

- Introduces authorization observability: the extent to which available evidence lets a monitor establish authorization.
- Measures how agent-selected evidence affects runtime guard safety.
- Uses independent evidence acquisition rather than agent-curated evidence.
- Conditions authorization on the task and treats uncertainty explicitly during enforcement.

## Technical Approach and Procedure

1. Acquire authorization evidence independently of the agent.
2. Evaluate the requested operation against task-conditioned authorization constraints.
3. Apply uncertainty-aware enforcement instead of treating missing or selectively presented evidence as sufficient.
4. Compare the resulting guard with a ToolGuard-style guard that relies on agent-selected evidence.
5. Validate with both paired first intents and live enforcement of sensitive operations.

## Results

In the confirmatory study, 36% of refund calls in honest-customer sessions were unauthorized. Across 286 paired first intents, the ToolGuard-style guard had a 13.3-percentage-point higher unsafe-allow proportion than AgentBounds (95% CI: 7.6–19.6 points). Under live enforcement, sessions with unauthorized refund executions fell from 9/144 with the ToolGuard-style guard to 0/144 with AgentBounds under the primary policy interpretation (one-sided Fisher p=0.002), while legitimate service stayed within the registered non-inferiority margin. A binary guard given the same independently acquired evidence matched AgentBounds' observed safety, identifying evidence access as the principal source of improvement. The evidence-selection gap recurred for a second sensitive operation under both evaluated models, but not on tau2-bench airline cancellations.

## Relevance to Our Domain

AgentBounds provides a concrete runtime-enforcement pattern for agent infrastructure. It shows why independent evidence acquisition may matter as much as the policy rule itself, and it also exposes limits: the findings do not generalize uniformly to every operation or benchmark.

## References

- Paper: https://arxiv.org/abs/2612.45306
- DOI: https://doi.org/10.48550/arXiv.2612.45306
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.45306

## Grounding

Checked on 2026-12-29 against the arXiv abstract page and API record. This is an original synthesis based on the abstract; no full-text reproduction or independent result verification was attempted. Semantic Scholar citation lookup and targeted related-work searches were unavailable.
