---
title: 'Good Readers Can Be Poor Writers: KV Cache Reuse in Looped Language Models'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: arXiv
source_url: https://arxiv.org/abs/2612.41143
date: 2026-12-24
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# Good Readers Can Be Poor Writers — KV Cache Reuse in Looped Language Models

## Overview
Looped Transformers execute shared layers for several passes per token and can write a different key–value cache at each pass. The paper shows that reading and writing policies are coupled: a policy that reads another policy's cache effectively may produce a poor cache when it must build that cache itself. Safe serving therefore requires cache keys that capture the complete read/write policy, not merely the set of stored passes.

## Problem Statement
Looped models can reduce KV memory by sharing or reusing cache entries across passes and policies. A cache hit is only useful if the reader and writer are compatible. Otherwise, prefix reuse can change later writes and silently alter generated replies, while an insufficient cache key can create incompatible hits.

## Key Contribution
- Separates the role of a cache writer from the role of a cache reader on frozen Ouro and ARLoop models.
- Traces cross-token read dependencies to derive prefill critical paths, copying bounds, and prefix-class counts for two-slot policies.
- Introduces class-keyed prefixes in vLLM to prevent silent corruption.
- Evaluates read-only terminal reuse, which shares a native-depth prefix across additional loop depths.

## Technical Approach
A four-pass policy can be represented by which earlier-token writes each pass reads. Changing an early read can alter hidden states and therefore later KV writes; changes can propagate through subsequent tokens even when some passes are discarded. The paper derives a critical-path expression of the form `D [R + (L−1)a]`, where `a` measures how far ahead a layer reads from earlier tokens. Serving mitigations key prefixes by compatible policy classes and restrict terminal reuse to read-only layouts that preserve the native prefix.

## Results
- On Ouro-1.4B over 1,280 MMLU-Pro items, policy 1133 led 1222 by 4.4 points when reading Ouro's existing cache, but trailed by 8.0 points when each policy built its own prefix.
- On ARLoop, pairing one policy's writes with another policy's reads could outperform both policies using their own caches.
- Class-keyed prefixes in vLLM prevented incompatible sharing and halved serving time for 8K prompts with 8-token replies in the reported workload; the gain was 1.04× at 256-token replies.
- Read-only terminal reuse achieved 2.97× faster prefill and reduced the reported cache footprint from 72 GiB to 24 GiB at 12 passes.

## Relevance to Our Domain
This is directly relevant to LLM serving because looped models make cache compatibility a function of execution history. Capacity optimizations must be paired with policy-aware cache keys and correctness checks; average accuracy alone can hide reply-level changes.

## References
- Paper: https://arxiv.org/abs/2612.41143
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.41143?fields=title,citationCount,year (citationCount 0 at check)
- Code: https://github.com/ElementQi/looped-kv
- Related work, LoopKV: https://arxiv.org/abs/2611.04137
- Related work, LoopServe: https://arxiv.org/abs/2612.20507
