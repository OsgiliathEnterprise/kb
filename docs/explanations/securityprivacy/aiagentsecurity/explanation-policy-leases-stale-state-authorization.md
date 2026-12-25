---
title: When Can a Disconnected Agent Act? Budgeted Policy Leases and Safe Abstention
  Under Stale State
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: When Can a Disconnected Agent Act? Budgeted Policy Leases and Safe
  Abstention Under Stale State (arXiv:2612.38927)'
source_url: https://arxiv.org/abs/2612.38927
date: 2026-12-24
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# Policy Leases — Time-Bounded Agent Authority

## Overview
An offline or disconnected agent may possess a cached authorization verdict even though its tool authority has changed since that verdict was produced. This paper replaces such cached decisions with time-bounded, authority-enforced predicate commitments called policy leases. When exact authority cannot be established, the agent must abstain safely rather than act on stale information.

## Problem Statement
Stale policy state can produce false allows: an agent may attempt an action that its current tools no longer permit. The difficult case is not simply adding a timeout to a cached decision; it requires proving which policy facts the agent can still certify while disconnected.

## Key Contribution
- Budgeted lease selection that maximizes weighted, certifiable ALLOW and DENY decisions above a flexibility floor.
- A separation between selecting authority evidence and continuing an agent action.
- ACFI, an exact message format for independent policy modules whose task interactions form a tree.
- A certificate language with explicit boundaries on what can and cannot be proved.

## Technical Approach
The lease selector chooses a feasible set of policy commitments under a budget while preserving a minimum flexibility requirement. ACFI carries exact policy messages and retains feasible signature correlations across the task-interaction tree. The evaluation compares exact and approximate authorization paths, including stale-cache and fail-closed scenarios.

## Results
- Across nine synthetic configurations and 108 timed runs, four exact solvers agree on the root exact budget tables.
- A dense binary semantic ACFI instance takes **50.25 ms**, versus **477.39 ms** for direct quotient solving: a **9.50×** speedup.
- A matched factored kernel takes **30.84 ms**.
- In scripted simulation, 720 proposals across three episodes produce **92 ALLOW** and **183 DENY** decisions, with **zero false authorizations**.
- A stale-cache baseline produces **136 false allows**; the proposed gate has no fail-open cases.
- Under a deny-weighted episode, no ALLOW can be certified; leases block **13 of 78** attempted updates.

## Relevance to Our Domain
Policy leases provide a conceptual model for offline agents, disconnected tools, and authorization based on possibly stale state. The work is a conditional authorization gate, not an end-to-end safety proof: the evaluation does not use an LLM, a production agent, real tool execution, or a physical device.

## References
- Paper: https://arxiv.org/abs/2612.38927
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.38927
