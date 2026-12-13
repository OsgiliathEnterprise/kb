---
title: 'DP-Bits: Bounding the Influence of Untrusted Data on AI Agent Planners with
  Priced Guidance'
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: DP-Bits: Bounding the Influence of Untrusted Data on AI Agent Planners
  with (arXiv:2612.05556)'
source_url: https://arxiv.org/abs/2612.05556
date: 2026-12-05
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# DP-Bits: Bounding the Influence of Untrusted Data on AI Agent Planners with Priced Guidance

## Overview
Prompt injection can turn agents against their users through instructions hidden in untrusted data. The standard secure-by-design pattern — a planner isolated from untrusted data writes code that an interpreter runs — sacrifices too much utility. DP-Bits recovers utility with a provable guarantee: every source of untrusted data gets a budget in bits, enforced by a *priced guidance* protocol where the planner's information about the data is metered and capped.

## Problem Statement
Recent methods give isolated planners limited hints about untrusted data to restore utility, but without a provable bound on hint influence they cannot rule out adaptive attacks — an attacker who observes how hints are used can craft data that steers the planner precisely through those channels.

## Key Contribution
- **Priced guidance protocol**: the planner agent asks a reader model multiple-choice questions about untrusted data and predicts each answer in advance; DP-Bits lets the actual answer deviate from the prediction only by a bounded factor, charging the source more bits the less expected the answer was.
- Per-source bit budgets: the influence of every hint is bounded by construction rather than measured after the fact (free-text hints resist such measurement).
- Evaluation on AgentDojo and AgentDyn with Qwen3.8-27B shows DP-Bits keeps much of the utility of an undefended agent while bounding influence; adaptive attacks undermine methods that give hints without a provable bound.
- Scaling property: stronger models solve more tasks at the same bit budget, so the security-utility tradeoff improves with model capability.

## Technical Approach
The protocol turns "how much may this data tell the planner?" into a pricing problem. Each answer to the planner's multiple-choice question has an information cost computed from the planner's own prediction: surprising answers (low predicted probability) cost more bits than expected ones. The source's cumulative bill cannot exceed its budget, so no single source of untrusted data — however adversarial — can push the planner's decisions beyond a quantified influence bound.

## Results
- On AgentDojo and AgentDyn, DP-Bits with Qwen3.8-27B retains much of an undefended agent's utility.
- Adaptive attacks succeed against hint methods lacking provable bounds; DP-Bits' per-answer bound holds by construction.
- At a fixed budget, stronger planner models complete more tasks — the defense scales with model capability rather than penalizing it.

## Relevance to Our Domain
One of the first agent-injection defenses with a *quantitative* security parameter (bits) that users can dial. It fits our ai-agent-security coverage next to envelope-layer defenses, intent contracts, and CapLite: unlike those, DP-Bits gives a provable bound on untrusted-data influence rather than heuristic filtering. The pricing idea — charging by surprise relative to the planner's own prediction — is a transferable pattern for any metered-information channel between isolated components in an agent stack.

## References
- Paper: https://arxiv.org/abs/2612.05556
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.05556 (citationCount 0 as of 2026-12-05)
