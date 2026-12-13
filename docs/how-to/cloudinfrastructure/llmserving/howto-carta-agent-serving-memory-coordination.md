---
title: 'CARTA: Coordinating Session Admission, Context Compaction, and Cache Eviction
  for Memory-Constrained LLM Agent Serving'
diataxis: How-to Guide
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: CARTA: Coordinating Session Admission, Context Compaction, and Cache
  Eviction (arXiv:2612.14381)'
source_url: https://arxiv.org/abs/2612.14381
date: 2026-12-10
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- how-to
---
# CARTA: Coordinating Session Admission, Context Compaction, and Cache Eviction for Memory-Constrained LLM Agent Serving

## Goal
Raise concurrency for batch agent workloads (many concurrent multi-step sessions sharing one serving engine, tool execution overlapping inference) under a fixed GPU memory budget, without the throughput collapse caused by uncoordinated cache eviction and context compaction.

## Context — the coordination failure
Growing prefix caches cap concurrency. Admitting too many sessions triggers repeated cache eviction → context recomputation → throughput collapse. Context compaction shrinks per-session footprints to allow more concurrency, **but** compacted contexts no longer match cached prefixes, forcing KV-state recomputation. Treating admission, compaction, and eviction as three independent controllers therefore fights itself.

## Procedure (CARTA's recipe, implemented on vLLM)
1. **Plan compaction early, in the harness.** For each *idle* session, generate a compaction plan that selectively masks older tool results, weighing cumulative token savings across future requests against the expected cost of recovering the masked results.
2. **Drive admission from projected post-compaction footprints.** The concurrency cap is adjusted dynamically using the *anticipated* memory footprint of idle sessions after their planned compaction — not their current footprint.
3. **Make eviction compaction-aware.** When selecting idle sessions to evict, weigh (a) immediate memory reclaimed by eviction and (b) sustained savings from compaction, against (c) expected re-prefill cost.
4. **Apply plans only when cache-safe.** The engine applies a compaction plan at prefix-lookup time **only if it preserves all reusable cached tokens** — otherwise the old prefix stays valid and no recomputation is triggered.

The unifying idea: use *anticipated* context reductions to coordinate admission and eviction **ahead of** actual compaction, so the three memory levers move together.

## Validation
- Memory-constrained **SWE-bench replays**: mean request throughput **+14–32%** over Concur, an adaptive admission controller for agent serving.
- Model-in-the-loop study (106 continuations from 49 SWE-bench Verified tasks): cumulative context tokens **−36%**, continuation resolution rate essentially unchanged (**71.7% vs 72.6%** without compaction).

## Checklist for Adopting on Your Stack
- [ ] Expose session idleness and a compaction-planning hook in the agent harness (plans must exist before admission decisions).
- [ ] Feed projected post-compaction sizes into the admission controller instead of current sizes.
- [ ] Score eviction candidates with both reclaim and re-prefill cost — never evict a session whose prefix cache would be wasted.
- [ ] Gate plan application at prefix lookup on "all reusable cached tokens preserved".

## References
- Paper: https://arxiv.org/abs/2612.14381 (cs.DC, cs.LG, cs.OS; 27 pages, 20 figures) — Yanhang Shi, Jian Li, Yong Liu; submitted 2026-12-09 (v1). All claims cross-checked against the arXiv abstract.
- Implementation base: vLLM
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.14381
