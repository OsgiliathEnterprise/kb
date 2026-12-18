---
title: 'SieveTok — Stateless Exact GPU Tokenization: Parameters and Performance Tables'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: SieveTok: Stateless, Exact GPU Tokenization with Bounded Memory and
  Per-Call State Reuse (arXiv:2612.28884)'
source_url: https://arxiv.org/abs/2612.28884
date: 2026-12-18
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# SieveTok — Stateless Exact GPU Tokenization: Design Parameters and Numbers

## Overview
Narayanan and Sridharan (Cerebras Systems) present SieveTok, a GPU tokenization design that keeps the **exact** greedy longest-match output of production BPE-style tokenizers while using **zero persistent device-side hash tables**. Instead of a resident hash map, it derives every call's state from a single compact device byte array via a six-stage pipeline, then discards the derived state at the call boundary — bounded memory and exact semantics at any vocabulary size.

## Problem Statement
Tokenizers sit on the critical path of routers, KV caches, and serving front-ends. Token-level trie matching on the GPU stalls; hash-table lookup fixes it but introduces correctness, memory, and lifecycle bugs in multi-process serving. The prior state of the art (RDKT) requires a **persistent** hash table sized to a worst-case vocabulary bound.

## Technical Approach (Six-Stage Pipeline)
1. **Match** — local longest-match computation.
2. **Load** — fetch compact byte-array entries.
3. **Insert** — populate derived per-token state.
4. **Conflict resolution** — first-writer-wins atomics (deterministic, exact output).
5. **Read-back** — materialize token IDs.
6. **Publish** — emit results; derived state (head/next/valid per token) is **reused on the next call boundary** rather than persisted.

Key invariant: state is call-scoped, derived fresh from the compact byte array — no device hash table survives between calls, so memory is bounded and multi-process safe.

## Reference Tables
### Throughput (tokens/sec), H100, vs prior GPU tokenizers
| Vocab | SieveTok vs FDBS | SieveTok vs RDKT |
|-------|------------------|------------------|
| 70k   | **2.07× faster** | n/a (below RDKT's 33.5M config) |
| 1.0M  | **1.50× faster** | **1.34× faster** than 33.5M RDKT |
| ≤1.0M | **5–7× faster** than TASTY (which loses accuracy at scale) | — |

### Latency per token (ms)
| System | 70k (H100) | 70k (RTX 5000 Ada) | 1.0M (H100) |
|--------|-----------|--------------------|-------------|
| TASTY  | **0.104** | 0.046 | 0.740 |
| RDKT   | 0.203     | 0.261 | — |
| FDBS   | 1.070     | 0.949 | — |
| SieveTok | 0.298   | **0.282** | **0.389** |

Trade-off to note: at small vocab TASTY has lower per-token latency (0.104 ms vs 0.298 ms on H100) — but TASTY is inexact at scale, and SieveTok wins by ~2× at 1.0M vocab where TASTY degrades 7×.

## Applicability Notes
- Choose when: exact tokenizer output must be preserved, serving is multi-process (no persistent device state to corrupt), or vocabulary sizes vary widely.
- Don't choose when: 70k-vocab single-process latency is everything and approximate tokenization is acceptable (TASTY wins there).

## Relevance to Our Domain
Tokenization cost matters in our gateway/routing layer where token counting gates KV-cache reuse and cost metering ([[reference-v3a-kv-cache-memory-budget-architecture]]). The stateless design is the interesting infra property: it removes an entire class of device-memory lifecycle bugs from GPU-side tokenizer deployments.

## References
- Paper: https://arxiv.org/abs/2612.28884
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.28884
- Related: how-to-prefix-cache-thrashing-admission-control
