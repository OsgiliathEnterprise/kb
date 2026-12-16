---
title: MModel — Object-Grounded Evidence Access for LLM-Based Microservice Diagnosis
diataxis: Explanation
domain: developer-tools-practices
topic: observability
source: 'arXiv: Object-Grounded Evidence Access for LLM-Based Microservice Diagnosis
  (arXiv:2612.24256)'
source_url: https://arxiv.org/abs/2612.24256
date: 2026-12-16
keywords:
- knowledge-base
- observability
- developer-tools-practices
- explanations
---
# MModel — Object-Grounded Evidence Access for LLM-Based Microservice Diagnosis

## Overview
A diagnostic agent investigating an incident doesn't fail mainly because the model reasons badly — it fails at the *evidence interface*: raw observability endpoints force the model to infer entities, relationships, and context every time it reads a signal. MModel inserts an object-centric semantic layer (inspired by UModel) between the agent and the telemetry sources, and shows that *how* the agent reaches evidence changes both the investigation effort and what remains verifiable.

## Problem Statement
Evidence acquisition in microservice diagnosis is an unmanaged variable: agents querying logs/metrics/traces directly must reconstruct the service topology and entity semantics ad hoc from raw payloads, burning tokens on orientation rather than diagnosis — and leaving no persistent, typed structure to support downstream use.

## Key Contribution
- **Three matched evidence-access modes**: direct source queries vs. object-scoped reads vs. object-scoped reads plus cross-domain topology navigation — same model and evidence sources, differing only in the access path.
- **Effort is where the win lives**: on 91 injected incidents (68 single-cause, 23 concurrent), topology-enabled object access cut tool calls by 53.5% and input tokens by 51.4%, and median wall time from 155.4 s to 112.9 s.
- **Honest accuracy reporting**: exact top-1 diagnoses moved from 77 to 84 out of 91 — real but not statistically significant (McNemar p=0.0654); direct-query and unguided modes are indistinguishable.
- **Final accuracy hides investigation structure**: propagation-edge F1 *dropped* (0.767 → 0.724) under object grounding — agents reach the right root cause via shorter paths and stop early, so correct diagnosis ≠ complete root-cause propagation.

## Technical Approach
The object layer exposes typed entities, relations, and context (topology) instead of raw endpoints. The ablation isolates semantic *grounding* from *navigation*: scoping evidence to objects alone doesn't beat direct queries; adding topology navigation is what collapses the orientation cost. The paper's most transferable insight is methodological — token/tool-call trajectories must be reported alongside final accuracy, because interface changes can silently shorten (or truncate) the causal chain an agent walks before answering.

## Results
- Tool calls −53.5%, input tokens −51.4%, median time 155.4 s → 112.9 s (object + topology mode).
- Exact diagnoses: 77/91 → 84/91 (p=0.0654, not significant).
- Propagation-edge F1: 0.767 → 0.724 — early stopping after root-cause identification.

## Relevance to Our Domain
Strong companion to our AIOps line (OpenRCA, incident-triage pipelines, CloudFS): the "object-centric evidence access" pattern is the diagnostic analogue of CloudFS's resource-as-file thesis — give agents a typed world model instead of raw APIs, and measure *trajectory effort*, not just hit rate. The propagation-F1 regression is a caution for anyone shipping RCA agents: a correct answer obtained via a truncated causal walk is a different product than one obtained via full propagation.

## References
- Paper: https://arxiv.org/abs/2612.24256
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.24256
