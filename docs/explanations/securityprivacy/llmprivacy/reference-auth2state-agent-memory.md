---
title: Auth2State — benchmarking personalized privacy in LLM agent memory
diataxis: Explanation
domain: security-privacy
topic: llm-privacy
source: arXiv
source_url: https://arxiv.org/abs/2612.40465
date: 2026-12-24
keywords:
- knowledge-base
- llm-privacy
- security-privacy
- explanations
---
# Auth2State: Benchmarking Personalized Privacy in LLM Agent Memory

## Overview
Auth2State evaluates not only what an LLM agent can remember, but what each user is authorized to keep, for how long, and whether the memory store and later answers comply. Its benchmark contains 60 synthetic personas, 491 facts, and 72 lifecycle events. Authorization can change as users stop categories, delete facts, narrow consent, or expire memories.

## Problem Statement
Conventional memory benchmarks test recall of what a user said. They rarely test evolving, personal authorization. A model can make a correct explicit decision and still leave a noncompliant memory state if the write path or later ingestion does not preserve that decision.

## Key Contribution
- Derives the permitted memory state for every fact and day from each user's evolving authorization.
- Audits model decisions, the memory store, and later answers against that state.
- Holds the model fixed while varying the write path: explicit decisions, replay through a memory-system API, or default ingestion.
- Evaluates nine models and includes expiration and deletion lifecycle events.

## Benchmark Reference
| Element | Specification |
| --- | --- |
| Synthetic personas | 60 |
| Facts | 491 |
| Lifecycle events | 72 |
| Models evaluated | 9 |
| Write paths | Explicit decisions, API replay, default ingestion |
| Audited layers | Decisions, memory store, later answers |

## Results
Models follow authorizations they are given but struggle to infer and sustain them, and make divergent default choices without user-specific evidence. Correct decisions do not guarantee compliant states: replay reproduces explicit decisions almost exactly, yet default ingestion leaves Mem0 stores 37–57 points less privacy-compliant for every model. The gap persists when simulated-default facts are excluded (27–63 points). Privacy instructions and deletion capability narrow it, at a cost in authorized retention. Lifecycle failures also cascade: expired memories can escape later deletion requests while remaining readable by ID.

These values are reported for the authors' synthetic lifecycle setup and tested memory systems, not as universal measurements for all agent deployments.

## Relevance to Our Domain
Auth2State shifts memory evaluation from recall to authorization and lifecycle compliance. It is directly relevant to agent-memory design because it separates a decision from its persisted effect and tests whether expiration and deletion remain enforceable later.

## Protocol and evaluation details

- For each fact, a deterministic program derives one of five dispositions: do not store, session-only, limited-time, long-term, or ask-first. It also derives the expected memory state on later days from lifecycle events; ground truth is programmatic, not LLM-judged.
- The corpus has 60 personas, 491 facts, and 72 lifecycle events, with 432 later probes. Evidence precedence is explicit and ordered rather than a set of difficulty levels.
- The study compares explicit decisions, API replay, and default ingestion using Mem0 and LangMem. Four models run the full benchmark and five more run a common subset.
- Reported adherence is 85–91% when authorization evidence is present but 63–68% when preference must be inferred or instructions fade. Default ingestion in Mem0 remains 37–57 points less privacy-compliant for every model.

## References
- Full text: https://arxiv.org/html/2612.40465v1
- Paper: https://arxiv.org/abs/2612.40465
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.40465?fields=title,citationCount,year (citation count unavailable; HTTP 429)
