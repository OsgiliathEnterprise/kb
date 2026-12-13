---
title: 'Write, Return, Reserve: KV Memory for Multi-User CPU LLM Servers under a Memory
  Budget'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: Write, Return, Reserve: KV Memory for Multi-User CPU LLM Servers under
  a Memory (arXiv:2612.02487)'
source_url: https://arxiv.org/abs/2612.02487
date: 2026-12-03
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# Write, Return, Reserve: KV Memory for Multi-User CPU LLM Servers under a Memory Budget

## Overview

A kernel-level study of why CPU inference servers waste memory — and a three-part fix (commit-on-write, return-on-finish, reserve-at-admission) that lets llama.cpp-style multi-user servers serve more concurrent requests on the same hardware. The central finding: unmodified llama.cpp peaks at **12.3×** the memory actually needed for identical workloads, because it commits the entire KV cache up front even though pages are only touched gradually.

## Problem Statement

On a CPU server (no GPU pool to hide behind), RAM is the hard constraint on how many concurrent LLM requests can be served. llama.cpp's multi-user server commits its whole key-value cache before any request uses it. The authors' kernel measurements pin the waste to two behaviors: **start-up zero-filling** (pages allocated and zeroed eagerly) and **cache clearing** (memory retained after a request finishes). Result: a fixed number of slots sized for worst-case context, with idle users holding RAM that active ones need.

## Key Contribution

- **Root-cause kernel measurement**: identifies startup zero-fill + post-request cache retention as the source of over-commitment in llama.cpp's multi-user server.
- **Write, Return, Reserve** — three coordinated changes:
  - *Write*: commit KV pages on first write instead of up-front allocation;
  - *Return*: hand each finished request's pages back to the kernel immediately;
  - *Reserve*: an external admission proxy computes each request's maximum KV requirement from model configuration and admits it only if the reservation fits a global memory budget.
- **Rigorous pre-registered evaluation**: 199 outcomes predicted before testing, 179 matched, every miss reported — an unusually honest benchmarking practice for a systems paper.

## Technical Approach

The design splits memory management from scheduling. The server itself becomes lazy: pages materialize as the KV cache is actually written and are released when a request completes, so resident memory tracks live work rather than slot count. Admission control moves to an out-of-process proxy that never sees token data — it only computes worst-case KV size (from model config: hidden size, layers, context length, dtype) per request and enforces a shared budget. This keeps the serving path untouched (greedy output and perplexity are bit-identical to unmodified llama.cpp in their tests) while turning "how many slots fit?" into "how much KV can I safely reserve right now?"

## Results

- **Peak memory**: for Qwen2.5-1.5B with 16k context per slot and prompt caching disabled, unmodified llama.cpp uses 12.3× as much peak memory as the modified server on identical requests.
- **Quality**: greedy outputs and perplexity match unmodified llama.cpp exactly.
- **Throughput at equal concurrency**: no statistically detectable difference (ratio 0.996, 95% CI 0.92–1.08) — returning memory costs nothing per-token.
- **Extra concurrency vs. queueing**: against a baseline that runs only the slots that fit and queues the rest, the modified server gains **1.17–1.26× throughput** while below CPU saturation; once the CPU saturates, throughput converges (requests start sooner, but each output token takes longer).
- **Scope of test**: 1B–14B models on both Intel and ARM hardware.

## Relevance to Our Domain

This is the CPU-side counterpart to GPU KV-cache management: if you self-host LLM inference on commodity servers (edge boxes, air-gapped environments, cost-constrained fleets), the binding constraint is RAM concurrency, not compute. The three-part pattern — lazy commit, eager return, budgeted admission — is directly transferable to any serving stack that pre-allocates per-session state. Two caveats worth keeping in mind: the throughput win only exists *below* CPU saturation (memory and compute are different bottlenecks), and the reservation model assumes worst-case context growth, so very bursty workloads will under-admit. The 199-prediction pre-registration also sets a useful standard for how to report systems experiments honestly.

## Paper Metadata (verified 2026-12-03)

- **Canonical arXiv title**: "Write, Return, Reserve: KV Memory for Multi-User CPU LLM Servers under a Memory Budget"
- **Authors**: Hariraam Kethisvarasuthan, Suresh Michael Peiris
- **Subjects**: cs.OS; cs.DC; cs.LG; cs.PF · Submitted 27 Nov 2026 (v1)
- **Artifacts**: code, data and scripts included as ancillary file (artifact.zip) · 23 pages, 6 figures, 21 tables

## References

- Paper: https://arxiv.org/abs/2612.02487
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.02487
