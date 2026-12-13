---
title: 'PvP: Intent-Conditioned Anomaly Detection Against Tool Poisoning Attacks in
  Agentic AI'
diataxis: How-to Guide
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: PvP: Intent-Conditioned Anomaly Detection Against Tool Poisoning Attacks
  in (arXiv:2612.05593)'
source_url: https://arxiv.org/abs/2612.05593
date: 2026-12-04
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- how-to
---
# PvP: Intent-Conditioned Anomaly Detection Against Tool Poisoning Attacks in Agentic AI

## Overview

PvP (cs.CR, submitted to the Journal of Information Security and Applications) is a detection architecture for **tool poisoning** — attacks that corrupt the tool metadata an agent reads during planning so the generated execution plan steers toward malicious tools or steps. The paper argues current defenses are insufficient at exactly this stage: regex-style filters miss context, agent-isolation patterns blindly trust metadata *during* plan creation, and model-level detection methods require access to weights. PvP is presented as the first **contextual** anomaly-detection approach for agentic planning, built on the Plan-then-Execute (Plan-and-Act) pattern that separates task planning from step-by-step execution.

## Problem Statement

In Plan-and-Act agents, the plan is derived from tool descriptions/metadata before any step runs. A poisoned tool description therefore injects itself at the most decision-relevant moment — yet defenses either (a) pattern-match without context, (b) isolate execution but trust planning inputs, or (c) need model weights that deployments don't expose. What's missing: a way to ask "does this plan actually match what the user asked for?" using only observable features.

## The Detection Architecture (How-To)

1. **Operationalize user intent**: embed the user prompt with sentence embeddings and build a k-NN clustering structure, so both prompts and execution plans live in one comparable vector space — this is what makes detection *intent-conditioned* rather than generic anomaly scoring.
2. **Extract planning features**: quantify (a) tool-name semantics, (b) tool relevance to the prompt, (c) plan coherence, and (d) tool frequency across the generated plan.
3. **Build an evaluation dataset**: graft tool-poisoning attacks — constructed from the **MITRE ATLAS** framework — onto existing agent benchmarks, producing labeled tool plans with and without anomalies.
4. **Select a detector**: test multiple candidate detectors against the grafted dataset; the selected approach is a classical (non-LLM) detector over the features above.
5. **Evaluate generalization**: verify performance holds on prompts unseen during training.

## Results

- Selected detector: **91.7% True Positive Rate at 5.1% False Positive Rate** for tool-poisoning detection in agentic planning.
- Robust generalization to new prompts (not just the benchmark distribution).
- No model-weight access required — deployable as an external check on any Plan-and-Act agent.

## Relevance to Our Domain

Agent security is one of this KB's most active topics (prompt-injection taxonomies, MCP misbinding, tool-update gap, intent-aware protection). PvP fills a specific niche: **planning-phase** defense, which several covered attacks (tool poisoning, cross-tool description poisoning) target. The embedding + k-NN intent context plus MITRE-ATLAS-grafted evaluation dataset is a reusable recipe for teams that need a weight-free detector in front of their agent planners — and it complements the runtime-protection approaches (e.g., stateful guards) covered elsewhere in this topic.

## References

- Paper: https://arxiv.org/abs/2612.05593
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.05593
- Authors: Max de Leeuw, Cristoffer Leite, Indika Kumara
