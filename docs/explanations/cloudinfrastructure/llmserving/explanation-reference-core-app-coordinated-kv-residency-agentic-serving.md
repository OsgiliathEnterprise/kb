---
title: Coordinated KV Cache Residency and Adaptive Prefix Eviction for Agentic LLM
  Serving
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: Coordinated KV Cache Residency and Adaptive Prefix Eviction for Agentic
  LLM (arXiv:2612.16206)'
source_url: https://arxiv.org/abs/2612.16206
date: 2026-12-11
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# Coordinated KV Cache Residency and Adaptive Prefix Eviction for Agentic LLM Serving

## Overview
Agentic LLM workloads are long multi-turn prompts with short outputs, so **reusing the KV cache of repeated prefixes is the main lever on time-to-first-token (TTFT)**. Serving stacks spread that cache over the accelerator memory of several data-parallel instances plus a shared host-memory pool — and **use the aggregate capacity badly**: tiers keep duplicate copies, instances are blind to each other's caches, and eviction models prefix reuse only coarsely. The paper formulates multi-instance KV caching as **maximizing reachable prefix reuse under a global memory budget**, and attacks it with two composable mechanisms: **CoRE** and **APP**.

## CoRE — Coordinated Residency Engine
- Manages **each KV block as one globally shared logical object** that every data-parallel instance can reach (instead of per-instance copies).
- **Reclaims duplicate copies first** — the cheapest memory to recover is memory spent storing the same block twice, so deduplication is the first eviction lever, before any hit-rate-based decisions.

## APP — Adaptive Prefix Portfolio
Three eviction-policy upgrades, each targeting a flaw in naive LRU-style prefix eviction:
1. **Evict first the suffixes that context rewriting has made unusable** — if the prompt prefix a suffix hangs off was rewritten, that suffix can never be hit again; retire it before contesting live blocks.
2. **Measure revisit gaps in interleaved requests rather than elapsed time alone** — agentic request streams interleave conversations; wall-clock age mis-ranks what will actually be reused.
3. **Switch online among three return-time models** — no single parametric model of "when will this block be referenced again" fits all workload phases, so APP adapts the model at runtime.

## Measured Results (vLLM + Mooncake, four agentic coding workloads)
| Configuration | Mean TTFT reduction |
|---|---|
| CoRE, with host-memory tier | up to **38%** |
| CoRE, no host tier | up to **52%** |
| APP alone | up to **34%** |
| APP vs LRU (simulation) | **+6.4 points** contiguous-prefix hit rate |

Note the counter-intuitive pattern: CoRE helps *more* without the host tier (52% vs 38%) — when duplicate GPU-resident copies are the scarce resource, deduplication pays off most; the host tier masks some of the waste.

## Relevance to Our Domain
- Direct companion to our BraidKV, xPool, and multi-tier KV-pool notes: BraidKV optimizes *placement by bandwidth demand*; CoRE/APP optimize *residency and eviction across instances* — orthogonal levers that could stack.
- "Globally shared logical KV object" is the design point any Mooncake/LMCache-style deployment should hit; if your serving stack still keeps per-instance duplicate KV, this quantifies what you're leaving on the table (up to 52% mean TTFT).
- The revisit-gap-over-elapsed-time insight is a cheap, transferable eviction-policy fix for any agent-gateway cache, not just KV.

## References
- Paper: https://arxiv.org/abs/2612.16206 (cs.DC primary, cs.AI) — 14 pages, 5 figures, 4 tables; submitted 2026-12-10, DOI 10.48550/arXiv.2612.16206
- Related in vault: `cloud-infrastructure/llm-serving/explanation-braidkv-bandwidth-demand-aware-kv-cache-placement.md`, `cloud-infrastructure/llm-serving/explanation-xpool-multi-tier-kv-pool-sparse-attention-serving.md`
