---
title: 'GGML Custom KV-Cache Eviction: Proposed Policy and API Verification'
diataxis: Explanation
domain: AI-LLM
topic: LLM-Infrastructure
source: DEV.to Tech News
source_url: https://dev.to/software_mvp-factory/wiring-ggml-tensor-ops-to-a-custom-kv-cache-eviction-policy-4a8p
date: '2026-12-31'
keywords:
- knowledge-base
- LLM-Infrastructure
- AI-LLM
- explanations
---
# GGML Custom KV-Cache Eviction: Proposed Policy and API Verification

The source article proposes a recency-weighted eviction policy for on-device LLM inference. The policy is a design idea, not a verified implementation: the article's Kotlin/JNI shim and performance claims should not be copied without testing against a pinned llama.cpp version.

## Proposed policy

For each cached position `i`, the article defines:

```text
score(i) = α × recency(i) + (1 - α) × attention_mass(i)
```

It suggests `α` around 0.6–0.7, eviction batches of 32–64 positions, and a target occupancy of roughly 70–80%. The intended trade-off is to preserve recent tokens and high-attention anchor tokens while reclaiming memory. These values are heuristics from the article, not measured benchmarks.

## Memory arithmetic

The article uses the same basic KV-cache formula as the existing KB memory-math note:

```text
KV bytes = 2 × layers × KV_heads × head_dim × sequence_length × bytes_per_element
```

Its example uses 18 layers, 8 KV heads, head dimension 256, 8,192 tokens, and two bytes per element. The result is 1,207,959,552 bytes, approximately 1.2 GB decimal (1.125 GiB), before framework overhead and concurrency.

## Important API discrepancy

The official `llama.h` header inspected from the current `ggml-org/llama.cpp` `master` branch declares:

```c
bool llama_memory_seq_rm(
    llama_memory_t mem,
    llama_seq_id seq_id,
    llama_pos p0,
    llama_pos p1);
```

It removes tokens belonging to a sequence in the position range `[p0, p1)`. The header states that removal returns `false` if a partial sequence cannot be removed, while removing a whole sequence never fails. The header also exposes `llama_memory_seq_pos_min` and `llama_memory_seq_pos_max` for inspecting occupied positions. The article instead names `llama_kv_cache_seq_rm`; that symbol was not found in the inspected header. The article's claim that this is the integration point “before appending each new K/V pair” is therefore unverified and may be version-specific or incorrect.

Do not treat the article's Kotlin/JNI example as a working integration. Pin the llama.cpp revision, inspect its memory API, and test removal, compaction, attention behavior, and memory recovery before using an eviction policy in production.

![Proposed eviction scoring and the verified range-removal API](ggml-kv-cache-eviction.svg)

## Operational guidance

- Start with truncation or a sliding window when the workload can tolerate lost context; add attention-aware scoring only if measurements show a coherence problem that justifies the complexity.
- Measure cache occupancy, prefill latency, decode latency, and answer quality before and after eviction.
- Verify whether a partial sequence removal is supported by the pinned API; the header notes that partial removal can fail.
- Re-evaluate the approach for hybrid attention architectures, where KV storage and cache behavior differ from the simple formula.

## References

- [Original DEV.to article: Wiring GGML Tensor Ops to a Custom KV-Cache Eviction Policy](https://dev.to/software_mvp-factory/wiring-ggml-tensor-ops-to-a-custom-kv-cache-eviction-policy-4a8p)
- [Official llama.cpp public header](https://github.com/ggml-org/llama.cpp/blob/master/include/llama.h)
- [Related KB note: KV-cache memory math](explanation-kv-cache-memory-math-12-open-models.md)
- [Related KB note: proactive learned KV eviction](../../aiinfrastructure/agentinfrastructure/explanation-kv-cheese-proactive-learned-kv-eviction.md)
