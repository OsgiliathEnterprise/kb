---
title: VAM — Decision-Value Memory Selection for LLM Agents (Trajectory-Grounded Valuation)
diataxis: Explanation
domain: ai-infrastructure
topic: agent-infrastructure
source: arXiv (2612.29081)
source_url: https://arxiv.org/abs/2612.29081
date: 2026-12-20
keywords:
- knowledge-base
- agent-infrastructure
- ai-infrastructure
- explanations
---
# From Relevance to Decision Value: Trajectory-Grounded Memory Valuation for LLM Agents (VAM)

## Overview
Memory selection for LLM agents is usually reduced to retrieval: pick the memory units most *relevant* (or *novel*) to the current query. This paper argues relevance is the wrong objective and replaces it with **decision value** — how much a memory unit actually contributes to downstream task utility, conditioned on the query. The resulting estimator, VAM (Value-aware Memory), scores memories directly from the agent's own accumulated execution histories, with no learned selector and no extra rollouts.

## Problem Statement
Agents that repeatedly operate in bounded workflow domains (same tools, same task shapes) naturally accumulate trajectories. Existing memory-value definitions ignore this asset: relevance-based retrieval can surface topically similar but useless memories, while generative or learned selectors demand additional training and interaction budget. Two open questions: when does an estimated value actually track downstream contribution, and how much trajectory evidence is needed for the estimate to be trustworthy?

## Key Contribution
- **Decision-centric value definition**: memory value = query-conditioned marginal contribution to downstream task utility, formalized via an average marginal-contribution interpretation.
- **VAM estimator**: a trajectory-grounded, low-overhead estimator that induces a plain Top-K memory selection rule — no additional model, no rollouts.
- **VRA (Valuation Reliability Assessment)**: a method to quantify how strongly available trajectory evidence supports the reliability of each valuation, answering the "how much history is enough" question.
- **Results**: favorable performance–cost trade-offs on HotpotQA (multi-hop QA), ALFWorld (embodied tasks), and ToolBench (tool use). Cross-task transfer on ALFWorld: values estimated only from training-task trajectories support selection on structurally matched unseen tasks. Valuation quality improves as execution history accumulates.
- Published at ICLR 2027 (38 pages, extensive ablations).

## Technical Approach
Rather than scoring memory units against the query embedding space, VAM mines past trajectories where a memory unit was (or could have been) in context, and estimates its average marginal effect on task outcomes given similar queries. Top-K selection then follows from the estimates. VRA acts as a confidence gate: with thin evidence, valuation is flagged as unreliable rather than silently trusted.

## Relevance to Our Domain
For teams operating agent platforms, this is the "memory as data asset" perspective: memory curation policies (eviction, promotion, budget) can be driven by measured decision value instead of similarity heuristics, and VRA gives an operational signal for when a memory corpus has too little usage history to justify value-driven pruning. Complements MemDirector (arXiv:2612.29028), which learns *how* to run the memory pipeline, while VAM scores *which* memories deserve context slots.

## References
- Paper: https://arxiv.org/abs/2612.29081
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.29081
- Related: MemDirector — policy-routed memory management (KB: explanation-memdirector-policy-routed-longterm-memory.md)
