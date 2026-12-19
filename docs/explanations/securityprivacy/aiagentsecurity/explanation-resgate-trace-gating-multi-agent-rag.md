---
title: ResGate — Trace Gating to Stop Cross-Context Propagation in Multi-Tenant Agentic
  RAG
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: arXiv
source_url: https://arxiv.org/abs/2612.18498
date: 2026-12-14
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# ResGate: Provenance Gating for Shared Memory in Multi-Tenant Agentic RAG

## Overview

Agentic RAG platforms persist agent traces and retrieval history in shared stores that are read back in *other* contexts — different tenants, sessions, or users. This paper shows that persistence is the vulnerability: an attacker who writes once into shared infrastructure can have the platform itself re-serve the payload everywhere. The proposed defense, ResGate, gates memory reads on provenance and tracks propagation with a typed ledger, eliminating both demonstrated attack classes with a 4% utility cost.

## Problem Statement

Isolation guarantees in multi-tenant agent platforms stop at session boundaries. Memory and trace stores are shared components with no security policy at the read path, so they become cross-context channels. Two questions follow: (1) can adversarial content injected once resurface for *other* tenants, and (2) can unshareable session history leak through retrieval-time steering?

## Key Contribution

- **TraceHijack**: a single poisoned memory write propagates as benign-looking "platform history" to unrelated tenants — demonstrated across 9/9 model×backend combinations.
- **ShadowLeak**: query steering makes cross-session retrieval turn a victim's own unshareable history into exfiltrable output — 8/9 combinations.
- Empirical audit of 6 agentic RAG frameworks and 165 memory stores: 37 of 365 memory slots (10.1%) structurally permit cross-context propagation.
- **ResGate**, two enforcement mechanisms with no model retraining: provenance-gated retrieval (a trace is eligible only for requests whose provenance matches its origin context) and a typed propagation ledger (records how each memory entry may flow between contexts).

## Technical Approach

ResGate treats propagation as an architectural property enforced at runtime, not a prompt-level policy. Every memory write is stamped with origin context and type; retrieval filters candidates by provenance before ranking, and the typed ledger refuses flows that cross a declared boundary. Evaluation has two halves: attack reproduction against 18 model×backend combinations (baseline vs. ResGate), and a utility check on four agentic benchmarks measuring task completion, retrieval precision, and tool-call accuracy.

## Results

- Attacks under ResGate: **0/18** successful (versus near-universal baseline success).
- Utility: ResGate retains **96%** of baseline task performance.
- The 10.1% structurally exposed slots show the problem is systemic across current open frameworks, not an implementation bug in one product.

## Relevance to Our Domain

For anyone operating agent platforms with persistent memory (LangGraph-style frameworks, Mem0-style memory layers, shared vector stores), this is a concrete architectural checklist: stamp provenance at write time, enforce it at the read path, and model allowed flows explicitly. It reframes memory poisoning from "input hygiene" to "capability control" — the same zero-trust logic applied to data planes. Pairs naturally with prior KB notes on KV-cache side channels and cross-tenant leakage in LLM serving.

## References

- Paper: https://arxiv.org/abs/2612.18498
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.18498
