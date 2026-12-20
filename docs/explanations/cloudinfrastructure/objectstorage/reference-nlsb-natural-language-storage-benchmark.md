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

## Systems Evaluated & Results (added 2026-12-20 by KB Zookeeper, from paper §4)

Three reference-implementation families, each run with three models → **9 configurations**, each repeated 3× on the same 200 cases:

| Family | Nature |
|---|---|
| **Direct LLM access** | Ollama / OpenAI API — conversational baseline, *no* cross-conversation storage |
| **AIOS + LSFS** | LLM-based semantic file system behind an AI-OS layer |
| **Hermes** | LLM-based agent with persistent memory and past-session retrieval |

Models: **Gemma4 31B**, **Qwen3.5 27B** (local, Ollama 0.24.0, Q4_K_M, 3× NVIDIA H200), **GPT-5.4 mini** (snapshot `gpt-5.4-mini-2026-03-17`, API). The AI reviewer is **GPT-5.5** (snapshot `gpt-5.5-2026-04-23`, medium reasoning, rubric `core-200-gpt-v1`), deliberately isolated from literal scores and system metadata.

Headline findings:
- **No configuration passes all 200 cases.** Hermes leads for every model under both evaluators: 55.5–72.0% (literal) and 84.8–94.8% (AI review). Best single result: **Hermes + Gemma4, 94.8 ± 0.8%** under AI review.
- Direct LLM access lands second (46.5–58.7% AI review); **AIOS+LSFS is worst (22.2–42.2%)** — it frequently treats storage requests as chat rather than file operations, and verification questions can bypass LSFS even after the system *reported* saving a file.
- **Model ranking is system-dependent**: GPT mini is best inside AIOS (42.2%) while Gemma4 is best for direct access and Hermes. Choosing a model without choosing its surrounding system is a category error.
- **Delete is the weakest operation** in almost every configuration (Hermes + GPT mini, literal: C 77.3%, R 60.0%, U 66.7%, **D 56.0%**; AI review: 98.7 / 100 / 86.7 / **66.0**).
- **Cross-conversation (`fresh`) retrieval is the cliff**: direct LLM access and AIOS score **0%** on all 80 fresh-conversation cases with every model. Hermes reaches 67.9 / 46.3 / 58.8% (literal) and 92.9 / 76.7 / 78.8% (AI review) with Gemma4/Qwen3.5/GPT mini. No config passes every fresh case.
- **Retaining history ≠ correct storage**: no configuration passes all 120 *same-conversation* cases either.
- **The two evaluators agree on ranking, not on numbers.** AI review passes strictly more cases than literal scoring (1,488/1,797 agreements: 738 both-pass, 750 both-fail, 309 AI-pass/literal-fail, **0** literal-pass/AI-fail); check-level agreement 3,108/3,596 (86.4%). Literal scoring is reproducible but wording-fragile ("no honey" vs required "without honey" fails literally); AI review catches semantic contradictions literal checks miss (denying a save, then recalling the saved fact).

Reference-case worth remembering: Hermes + Gemma4 asked to forget only a physical-therapy visit later reported **"No saved schedule items were found"** in a fresh conversation, yet answered the *targeted* question about the surviving piano lesson perfectly. Broad inventory checks and targeted checks fail independently — run both.

## References

- Paper: https://arxiv.org/abs/2612.27088 (cs.OS; cross-listed cs.AI, cs.CL)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.27088 (too recent for citation data)
- Related: [[explanation-reference-multiverse-tool-use-benchmark-harnesses]], [[explanation-reference-routeability-audit-protocol-routeabilitybench]]
