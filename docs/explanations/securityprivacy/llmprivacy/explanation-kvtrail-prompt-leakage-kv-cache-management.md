---
title: 'Your Cache Leaves a Trail: Prompt Leakage through CPU-GPU KV-Cache Management'
diataxis: Explanation
domain: security-privacy
topic: llm-privacy
source: 'arXiv: Your Cache Leaves a Trail: Prompt Leakage through CPU-GPU KV-Cache
  Management (arXiv:2612.27785)'
source_url: https://arxiv.org/abs/2612.27785
date: 2026-12-18
keywords:
- knowledge-base
- llm-privacy
- security-privacy
- explanations
---
# KvTrail — Prompt Leakage Through CPU-GPU KV-Cache Management

## Overview
KvTrail shows that you do not need to read a victim's KV cache to learn what they asked. Long-context serving routinely offloads KV state to CPU memory and pulls back only the entries each query needs ("query-driven KV selection"). The *decisions* about which blocks to load, keep, and evict form an input-dependent footprint — and that footprint leaks prompt content. This is the first systematic study of prompt leakage through KV-cache management behavior itself, extending the inference privacy boundary from "what is cached" to "how the cache is managed."

## Problem Statement
KV offloading is the standard answer to GPU memory pressure (see also [[explanation-coda-lossless-kv-cache-offloading]], [[explanation-spillkv-four-tier-recoverable-kv-memory]]). Because selection is query-driven, two prompts with different content produce different reuse/loading/eviction patterns. If an adversary can observe those patterns — through a compromised metadata consumer or through contention on a shared GPU — the management channel becomes a side channel, even though prompt text and KV tensor values are never touched.

## Attack Model
Two independent observation paths, combined into four attack variants:
1. **Metadata path** — correlate cache-management records exported to a compromised metadata consumer (the bookkeeping layer that offloading systems expose for scheduling/prefetching).
2. **Hardware path** — probe a shared GPU to extract anonymous activity patterns (transfer/load timing signatures).

From these, KvTrail infers: prompt **domains**, user **intents**, **sensitive attributes**, and **keywords** — coarse-grained attribute inference to fine-grained semantic recovery.

## Results
- Up to **96% prompt-domain accuracy** via the metadata path; **90%** via the hardware path.
- **85.2% domain accuracy from CPU-GPU transfer-contention measurements alone** — offloading activity, without any metadata export, is already an exploitable signal.
- Evaluated on three representative KV-selection systems, each paired with a different LLM.

## Relevance to Our Domain
Our LLM-serving notes treat tiered KV caches almost exclusively as a performance lever; KvTrail forces a second axis: **the control plane is a confidentiality boundary**. Practical implications for platform operators:
- Cache-management metadata feeds (for schedulers, observability, autoscalers) are sensitive telemetry — treat them like model inputs, not like logs.
- Multi-tenant shared-GPU deployments should assume transfer-pattern probing is feasible; the growing list of cross-tenant leaks ([[explanation-routeleak-contention-leakage-cache-aware-routers]], [[explanation-beyond-kv-isolation-speculative-corpus-leakage]]) suggests routers, caches, and now the offloading control loop all leak.
- Confidential-computing designs ([[explanation-bolt-kv-confidential-llm-serving]], [[explanation-o-moe-oblivious-moe-confidential-inference]]) should explicitly cover eviction/load *patterns*, not just block contents — an oblivious access schedule may be required.

## Cross-Checks & Adjacent Literature (verified 2026-12-18)
- **Metadata verified against arXiv**: v1 submitted 2026-12-17 (cs.CR), Chong Zhang and 8 co-authors (Peng Sun, Xiang Li, Juan Luo, Jiahui Hu, Xiaoyi Pang, Liantao Wu, Honglong Chen, Zhibo Wang). All headline numbers (96% / 90% / 85.2%) match the abstract exactly.
- **Prior art in the same leakage family** — KvTrail's novelty claim is specifically about *query-driven CPU-GPU management decisions*; content-level KV side channels were already known:
  - "Spill The Beans" (arXiv:2505.00817) — CPU cache side-channels leaking prompts from shared LLM serving.
  - "The Early Bird Catches the Leak" (arXiv:2409.20002) — timing side channels against LLM inference.
- **Where the exploitable machinery ships today**: vLLM's tiered KV-cache offloading (blog, 2026-09-10) is exactly the query-driven selection design KvTrail attacks — the paper's threat model is not hypothetical future architecture, it is shipping OSS serving stacks.
- **Defense implication sharpened**: an *oblivious* (content-independent) load/evict schedule is the natural countermeasure for the hardware path, but note the metadata path leaks through exported bookkeeping records too — obfuscating one path does not close the other.

## References
- Paper: https://arxiv.org/abs/2612.27785
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.27785
- KV offloading background: https://bentoml.com/llm/inference-optimization/kv-cache-offloading
- Related leakage: https://arxiv.org/abs/2505.00817 · https://arxiv.org/abs/2409.20002
- vLLM tiered KV offloading: https://vllm.ai/blog/2026-09-10-tiered-kv-offloading
