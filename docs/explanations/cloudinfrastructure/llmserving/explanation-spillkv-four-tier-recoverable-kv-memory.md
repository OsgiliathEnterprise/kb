---
title: SpillKV — O(1) GPU-Memory Unbounded Context via Four-Tier Recoverable Forgetting
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: Forgetting Is Affordable When Information Is Recoverable: Unbounded-Context
  Hybrid LLMs with O(1) GPU Memory (arXiv:2612.24831)'
source_url: https://arxiv.org/abs/2612.24831
date: 2026-12-16
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# SpillKV — O(1) GPU-Memory Unbounded Context via Four-Tier Recoverable Forgetting

## Overview
SpillKV reframes KV-cache eviction with one principle: *forgetting is affordable when the forgotten content remains recoverable*. It equips hybrid recurrent-attention LLMs with a four-tier memory hierarchy — a small GPU-resident window, a fixed recurrent summary, learned verbatim passages, and a host-memory mirror of the full transcript — and trains the model, via frozen-prefill reinforcement learning over internal cache-status cues, to know what it still remembers and to search-and-reread from the host mirror when it doesn't. GPU memory and per-step cache reads stay O(1) regardless of context length.

## Problem Statement
Conventional KV caches grow linearly in GPU memory with context length T, which is the dominant scaling wall for long-horizon agents and million-token sessions. Existing compression/eviction schemes discard information irreversibly, so aggressive forgetting breaks exact recall; positional-extension tricks (e.g., YaRN) still scale memory. The missing piece: make eviction lossless *in expectation* by keeping a cheap recoverability path off-GPU.

## Key Contribution
- **Four-tier architecture**: L0 recent tokens (GPU), L1 fixed recurrent summary (GPU), L2 learned verbatim passages (GPU), L3 full-transcript host text mirror. Only L0–L2 consume GPU memory, all bounded.
- **Introspective cache-status cues**: the model is trained (RL over internal cues, with prefill frozen) to distinguish "fits in my GPU memory" from "faded or overflowed," and to respond accordingly — answer directly, or issue L3 searches and re-read excerpts *without prefix recomputation*.
- **Recoverable exact recall at scale**: on Qwen3.5-9B, 8/9 boundary-exact (5/9 strict) paired 4M-token recall in flat GPU memory, vs 1/9 for 16× YaRN; 1M-token lookups go from 0% to 100% success as fact density varies across 1–10,000 facts.
- **Agent memory gains**: on Qwen3.6-35B-A3B, LongMemEval more than doubles (20.5 → 45.3) over a matched sliding-window agent at KV ≤ 768 — roughly 130× smaller KV footprint than 100K Full-GQA.

## Technical Approach
Hybrid recurrent-attention backbones already compress history into recurrent state; SpillKV adds the L2/L3 tiers and, critically, the *metacognition layer*: instead of assuming the cache contains the truth, the model reads its own cache-status signals as RL observations, learning a policy over &#123;answer, search L3, reread&#125;. Because L3 is plain host text, spill costs are bandwidth, not recomputation; retrieval re-reads excerpts as new foreground context.

## Results
- General capability preserved (comparable five-benchmark averages vs baseline).
- Flat O(1) GPU memory across millions of tokens with near-perfect boundary-exact long-range recall.
- Selective memory measurably strengthens long-horizon agent tasks (LongMemEval 2×+).

## Relevance to Our Domain
For agent infrastructure teams, this is a compelling alternative to the two dominant playbooks — bigger KV budgets or RAG bolted on top. The design pattern (bounded hot state + cheap complete cold mirror + trained introspection about what's in hot state) is directly transferable to agent memory subsystems and to serving fleets where per-request KV residency is the scarce resource. It also gives a concrete answer to "when is lossy eviction safe?": when retrieval back into context is cheaper than maintaining the cache.

## References
- Paper: https://arxiv.org/abs/2612.24831
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.24831
- Related: KV-cache compression line (MosaicKV, DEFECT, KV-Cheese in this KB), hybrid linear-attention models, YaRN positional extension, LongMemEval
