---
title: Storage-Backed KV — The Case for Storage in Agentic Inference Platforms
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: Building Agentic Inference Platforms: The Case for Storage (arXiv:2612.29155)'
source_url: https://arxiv.org/abs/2612.29155
date: 2026-12-18
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# Storage-Backed KV — Why Agentic Inference Needs a Storage Tier, Not Just More HBM

## Overview
*Editorial note (2026-12-18): author attribution corrected after audit — the paper is by Terner, Pan, Tarasov, Stoica and Trivedi, not the previously named author.* Terner et al. argue that agentic serving changes the economics of the KV cache: long-lived tool loops repeatedly reactivate the same context state, so KV is no longer ephemeral per-request state but a **reused, cacheable object** — and HBM alone can't hold the working set. Through a simple capacity model, the paper positions storage as a first-class bandwidth-constrained resource in LLM serving, alongside compute and memory.

## Problem Statement
Agentic workloads (multi-step tool loops, persistent sessions) amortize prefill across turns *if* KV state survives between them. HBM capacity is too scarce and expensive to retain millions of tokens of session KV, so platforms either recompute (wasting FLOPs and latency) or drop state (breaking long-horizon agents). The missing design axis: a storage tier that holds KV state and feeds decode hardware at line rate.

## Key Contribution
- A **capacity model** showing storage bandwidth is a co-equal bottleneck to compute and HBM for KV reuse — the binding constraint on how much session state can stay hot.
- A **taxonomy of KV cache offloading along two axes**: eviction policy (what to keep/evict) and transfer mechanism (how it moves).
- Analysis of NVMe tiers as the practical capacity backbone, and **heterogeneous CXL memory expansion** as the bridge between HBM and NVMe latencies.
- Framing of the **KV cache-centric agentic inference platform** as a systems architecture, not a model-level trick.

## Technical Approach
The paper reasons from first principles rather than benchmarks: given session lengths, reuse rates, and decode hardware demands, it derives what offload bandwidth and capacity tiers must deliver for KV reuse to pay off. Eviction policy choices (LRU-like vs semantic/turn-aware) trade capacity efficiency against predictability; transfer mechanisms (DMA/NVMe-oE/CXL pooling) trade latency against bandwidth. CXL sits in the middle of the hierarchy, offering memory-semantic capacity between HBM and block storage.

## Results
No new empirical benchmark — the contribution is the capacity model and the architectural framing. The concrete claim: storage is *load-bearing* in agentic serving designs, and ignoring its bandwidth budget silently bounds achievable session length and concurrency.

## Relevance to Our Domain
Pairs directly with our KV-management notes ([[reference-v3a-kv-cache-memory-budget-architecture]], [[how-to-prefix-cache-thrashing-admission-control]]): V3A budgets a static memory layout, this paper motivates the *tier below* it. It also connects to our Kubernetes/storage-infrastructure coverage — KV-centric NVMe/CXL layers are the storage-adjacent systems that platform teams will have to operate. Practical takeaway: when sizing agent platforms, budget storage bandwidth (not just capacity) against decode-time reload demands.

## References
- Paper: https://arxiv.org/abs/2612.29155
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.29155
- Related: how-to-prefix-cache-thrashing-admission-control, explanation-cp-kv-sharding-context-parallelism
