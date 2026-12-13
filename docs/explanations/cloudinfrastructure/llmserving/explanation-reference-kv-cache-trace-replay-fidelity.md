---
title: What a KV-Cache Trace Must Preserve for Replay
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: What a KV-Cache Trace Must Preserve for Replay (arXiv:2612.07778)'
source_url: https://arxiv.org/abs/2612.07778
date: 2026-12-07
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# What a KV-Cache Trace Must Preserve for Replay

## Overview
A measurement study answering a deceptively simple question: what information must a serving-trace release contain so that replaying it through a cache simulator reproduces the behavior of the real system? The answer: for prompt-prefix KV-cache identity, **one parent reference and one fresh-block count per request** is sufficient, and the authors validate this across six public traces with billion-scale PrefixSim comparisons.

## Problem Statement
KV-cache/prefix-cache policies are evaluated offline by replaying traces, but released traces are anonymized and compressed in ways that may destroy exactly the structure replay needs. If a decoded trace no longer identifies which requests share complete prompt prefixes, simulated hit rates silently diverge from the served system — and policy decisions built on those simulations are wrong.

## Key Contribution
- A sufficiency result: given a fixed touch sequence, corresponding initial state, and policy inputs, a per-request (parent reference, fresh-block count) pair preserves **serial replay under label-equivariant transitions** — i.e., it reconstructs which complete prompt prefixes share KV-cache identity.
- Large-scale validation: across six public traces, source vs. decoded releases agree on aggregate counts and parsed-hole digests in twelve x86 PrefixSim comparisons, each covering 1,113,046 requests and 1,293,782,180 complete-block occurrences.
- Compression measurement: chronological layout uses 24.7–26.3% fewer compressed identity bytes than an exact sorted trie on TraceB and 10.4–10.7% fewer on Chutes under matched codecs (ordering reverses under zstd on a tiny synthetic fixture — codec choice matters at small scale).
- Concurrency caveat: widening LRU replay admission from 1 to 128 workers changes served-block hit rate and offered-block rate (8,192-block working set, TraceA/Thinking/FreeInference) — parallel replay is not transparent.
- Fidelity bound vs. a real server: in a one-token SGLang vs. simulator pilot, submission and admission orders differ on FreeInference; on the held-out window, aggregate errors stay within 0.36% while per-request agreement is only 91.13–92.33%.

## Results
Aggregate-level replay fidelity is high (≤0.36% final-page-adjusted error), but per-request agreement hovers around 91–92% — enough that request-level conclusions from replay should be treated with suspicion, especially where admission ordering interacts with concurrency.

## Relevance to Our Domain
Directly actionable for anyone running LLM-serving cache experiments: it tells you what to demand from trace releases (parent refs + fresh-block counts), what to record when publishing traces, and which replay pitfalls (parallel admission, order divergence against engines like SGLang) invalidate per-request claims. Complements the vault's KV-cache compression and serving-simulation notes.

## References
- Paper: https://arxiv.org/abs/2612.07778
- Related in vault: `cloud-infrastructure/llm-serving/explanation-aggron-agentic-kv-cache-compression.md`, `cloud-infrastructure/llm-serving/explanation-barter-kv-retention-workflow-progress-tool-interleaved.md`
