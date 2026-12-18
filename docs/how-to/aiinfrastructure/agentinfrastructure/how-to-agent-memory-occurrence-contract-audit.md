---
title: Agent Memory Auditing — Occurrence Contracts and Storage Audits for Lossless
  Memory
diataxis: How-to Guide
domain: ai-infrastructure
topic: agent-infrastructure
source: 'arXiv: Lossless Is Not a Benchmark Score: An Occurrence Contract and Storage
  Audit for Agent Memory (arXiv:2612.25039)'
source_url: https://arxiv.org/abs/2612.25039
date: 2026-12-18
keywords:
- knowledge-base
- agent-infrastructure
- ai-infrastructure
- how-to
---
# Auditing Agent Memory — From "Lossless" Claims to Machine-Checkable Occurrence Contracts

## Overview
Mishra (AISSFS Research) attacks the most overused claim in agent-memory products: "lossless storage". The paper's core move is semantic — losslessness must mean **every user-revealed fact persists in a retrievable form**, not just that embeddings can be reconstructed or benchmark scores are high. It formalizes this as a stable, machine-checkable **occurrence contract**, then audits 84 public agent-memory artifacts against it. Result: zero artifacts pass; 41.7% fail the most basic storage requirement, and 56% of failures are *silent* (the memory confidently answers wrong).

## Problem Statement
Agent-memory evaluation has become saturated and detached from persistence: retrieval metrics can be high while facts are silently dropped, consolidated away, or deleted. Without an artifact-level definition of what "stored" means, "lossless" is unfalsifiable marketing.

## Procedure (How-to Audit an Agent Memory System)
1. **Define the occurrence contract**: enumerate every user-revealed fact (occurrence) and specify the required surviving state — the fact must remain *retrievable*, not merely reconstructible from embeddings or summaries.
2. **Classify loss mechanisms**: use the paper's taxonomy — **9 mechanisms across 6 failure surfaces**. Typical surfaces: ingestion (fact never written), consolidation (summarizer drops it), lifecycle (TTL/capacity eviction), retrieval (stored but unreachable). Missing (never stored) is the single most common mechanism (180 annotations in the corpus).
3. **Instrument the storage layer**: at each write/consolidate/evict boundary, log whether each tracked occurrence survives, so loss can be attributed to a specific surface rather than inferred from final-answer errors.
4. **Run contract checks per occurrence**: query each fact through the system's own retrieval path; classify pass/fail per mechanism.
5. **Separate silent from detectable failures**: 56% of failures produce confident-but-wrong answers — these need explicit provenance ("was this ever stored?") in answers, not just better retrieval.
6. **Refuse "lossless" labels** for any system that fails storage-side checks, regardless of benchmark scores (LoCoMo-style scores are reported but the claim lives or dies on the storage audit).

## Results
- Corpus: **84 public agent-memory artifacts**, 535 annotated loss events.
- **41.7% fail** the most basic requirement (facts not stored in retrievable form); **zero of 84 fully pass** the contract.
- Failure taxonomy: 9 mechanisms × 6 surfaces; Missing is dominant.
- Silent-failure rate among losses: **56%**.

## Relevance to Our Domain
Directly operationalizes our agent-memory coverage ([[explanation-facts-first-episodic-memory-coding-agents]], [[how-to-semantic-dedup-episodic-memory-replay]]) — Facts-First fixes the ingestion side of this taxonomy; the occurrence contract is the missing *verification* step: a checklist any agent-memory component we build or adopt should pass before we call it persistent. Useful also as procurement due-diligence for third-party memory products.

## References
- Paper: https://arxiv.org/abs/2612.25039
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.25039
- Related: explanation-facts-first-episodic-memory-coding-agents, how-to-semantic-dedup-episodic-memory-replay
