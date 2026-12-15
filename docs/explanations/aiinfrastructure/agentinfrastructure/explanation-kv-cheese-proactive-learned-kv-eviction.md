---
title: KV-Cheese — Proactive Learned KV Eviction for Long-Horizon Agents
diataxis: Explanation
domain: ai-infrastructure
topic: agent-infrastructure
source: 'arXiv: KV-Cheese: Proactive Learned KV Eviction for Long-Horizon Agents (arXiv:2612.22802)'
source_url: https://arxiv.org/abs/2612.22802
date: 2026-12-15
keywords:
- knowledge-base
- agent-infrastructure
- ai-infrastructure
- explanations
---
# KV-Cheese: Proactive Learned KV Eviction for Long-Horizon Agents

## Overview

Long-running tool-using agents accumulate enormous key-value (KV) caches: exploratory reasoning chains and tool observations routinely make up more than two-thirds of the resident context, exhausting GPU memory and thrashing the prefix cache when several agent sessions share one local serving stack. KV-Cheese (Sun, Zhao & Lu, Dec 2026) attacks this from both sides at once — a learned eviction policy that predicts *which* cached tokens will still be needed, and a sparse serving runtime that turns evicted KV bytes immediately back into usable capacity without paying a re-prefill.

## Problem Statement

Existing mitigations are partial. Architectural compression and quantization shrink the per-token KV footprint, but the attention cache still grows linearly with trajectory length. Training-free eviction heuristics (recency or attention-score based) are cheap but destructive: they tend to inflate the number of model turns and tool calls because the agent loses context it later needs — even when the final pass rate looks unchanged, cost and latency silently regress.

## Key Contribution

- A **Dual-Delta controller**: a lightweight learned component that keeps episode history and its committed eviction decisions in a constant-size recurrent memory, so eviction is proactive (future context demand is predicted) rather than reactive.
- A **low-intrusion sparse serving runtime** co-designed with the controller: it preserves logical prefix reuse, continues decoding without any re-prefill after eviction, and asynchronously reclaims freed physical slots.
- Evidence that eviction policy and serving runtime must be co-designed: a good policy in a naive runtime still pays re-prefill and loses prefix-cache locality.

## Technical Approach

The controller observes the delta between what the agent has committed to and what it is likely to revisit, and selects KV segments for removal. The runtime then treats those segments as holes in the logical prefix — the sequence keeps decoding as if the cache were dense, while physical GPU slots are reclaimed in the background and returned to the pool.

## Results

- On SWE-Bench Pro V2 with roughly **60% of the KV cache evicted**, KV-Cheese matches the FULL-KV pass rate with only modest trajectory overhead, avoiding most of the extra turns, tool calls, and context growth that training-free heuristics cause.
- In multi-turn serving, converting evicted KV directly into reusable capacity raises peak throughput ~**40%** over an elastically pooled no-eviction baseline and nearly **doubles** FULL-KV peak throughput.
- On the Hard-51 split, full-batch solved-task throughput is nearly **3×** that of FULL-KV.

## Relevance to Our Domain

Agent infrastructure at scale is bounded by KV memory, not FLOPs. This paper is a data point that learned, agent-aware cache management is now a first-class serving-plane concern, alongside quantization and paging — directly applicable to any stack running multi-session coding/tool-use agents on local GPUs.

## References

- Paper: https://arxiv.org/abs/2612.22802
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.22802?fields=citationCount,year
