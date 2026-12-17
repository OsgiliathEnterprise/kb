---
title: 'NLSB — Natural Language Storage Benchmark: Can GenAI Interfaces Actually Store
  and Retrieve Correctly?'
diataxis: Explanation
domain: cloud-infrastructure
topic: object-storage
source: 'arXiv: Exploring Natural Language Interfaces for Storage Systems (arXiv:2612.27088)'
source_url: https://arxiv.org/abs/2612.27088
date: 2026-12-17
keywords:
- knowledge-base
- object-storage
- cloud-infrastructure
- explanations
---
# NLSB — Reference for Testing Natural-Language Interfaces to Storage Systems

## Overview

Storage systems expose structured APIs with precisely defined semantics (create, read, update, delete; consistency; durability). As generative AI becomes the front door for user interactions, users increasingly *assume* they can store and manage information by just talking to it. This paper asks — and provides the first systematic instrument for — whether natural-language requests actually convey precise storage semantics and get executed correctly. The instrument is **NLSB (Natural Language Storage Benchmark)** by Yanzhao Wu and Raju Rangaswami.

## Benchmark Specification (lookup)

| Element | Detail |
|---------|--------|
| Test cases | **200 synthetic CRUD cases** |
| Protocol | **Implementation-independent** — any natural-language-facing storage system can be plugged in |
| Checks | (1) successful creation + faithful retrieval of information; (2) requested state changes actually applied; (3) **preservation of unaffected information** (no collateral mutation) |
| Scope | Within a single conversation **and across conversations** (cross-session state persistence) |
| Evaluation | Comprehensive experiments across multiple reference implementations |
| Verdict | Reliable storage via natural-language interfaces **remains an open challenge** |

## What Each Check Exposes

- **Create/retrieve failures** → the GenAI layer treats storage as ephemeral chat memory; answers drift or vanish.
- **Missed state changes** → updates acknowledged in prose but never persisted (silent no-ops).
- **Collateral damage** → an edit to one record corrupts or drops others; the analogue of a broken write isolation guarantee, invisible in a fluent conversation.
- **Cross-conversation failures** → the interface has no durable state model between sessions; "memory" is reconstructed, not stored.

## Operational Takeaways

1. **Don't trust an LLM-mediated interface as a system of record** until CRUD semantics, update application, and non-interference have been tested — fluency is not durability.
2. Use NLSB's three-property protocol as a checklist when adopting GenAI front-ends over object stores, KV stores, or metadata catalogs: *retrieve-faithfully, mutate-exactly, preserve-the-rest*.
3. Test **cross-session persistence** explicitly — most failures concentrate where conversational context ends and stored state should begin.
4. The benchmark is structured-API thinking applied to GenAI: the storage community's semantics vocabulary (CRUD correctness, state preservation) is the right audit frame for AI-mediated data layers.

## References

- Paper: https://arxiv.org/abs/2612.27088 (cs.DB / cs.DC)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.27088 (too recent for citation data)
- Related: [[explanation-reference-multiverse-tool-use-benchmark-harnesses]], [[explanation-reference-routeability-audit-protocol-routeabilitybench]]
