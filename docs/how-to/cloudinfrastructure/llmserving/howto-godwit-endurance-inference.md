---
title: 'Godwit: Burning Model Weights for KV Cache During a Single Generation'
diataxis: How-to Guide
domain: cloud-infrastructure
topic: llm-serving
source: arXiv (2612.40182)
source_url: https://arxiv.org/abs/2612.40182
date: 2026-12-27
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- how-to
---
# Godwit: Burning Model Weights for KV Cache During a Single Generation

## Overview

A fixed language model has a hard memory horizon: its weights and its growing key-value cache eventually fill the device memory. Godwit Endurance Inference (GEI) uses nested model configurations to release weights during one generation and give the freed memory to the KV cache. It is a memory-scheduling method, not a general compression algorithm.

## When to Use This

Use this procedure when a serving stack already provides nested sub-configurations and can manage allocations and cache growth carefully. The paper's measurements are most relevant to batched serving with trained-nesting checkpoints; it does not establish that every model or single-sequence deployment can benefit.

## Procedure

1. **Verify the nested-configuration assumptions.** Each burn level must be a shared allocation with no retained weights, and the cache must be able to grow without recopying.
2. **Estimate whether burning can help.** The context memory accumulated by a task must be comparable to the burnable weight budget. The paper finds this condition more plausible in batched serving than for one sequence.
3. **Compute a burn schedule.** Model generation as finite-horizon control under the constraint `W(c_t) + K_t <= M`, with downward-only, irreversible burns. The paper solves the schedule with dynamic programming.
4. **Transfer the cache and test the switch.** A smaller configuration may read a cache written by a larger parent. Measure distribution shift and accuracy, including a switch from the first token and mid-answer.
5. **Compare at equal memory.** Evaluate GEI against KV-cache eviction methods rather than comparing only generation length.

## Key Contribution

The paper formulates in-generation weight burning as constrained control and identifies three conditions for a usable framework: a useful memory budget, allocation/cache support, and a safe configuration switch. Its dynamic program chooses when to burn rather than assuming that the longest possible generation is always desirable.

## Results

On Qwen3-8B at batch 1, the burned run extends the horizon by exactly the predicted **36,864 tokens**. On Gemma 3n E4B at batch 16, the pre-registered run reports **19,455 additional tokens per sequence**, within one token of the registered **19,456** value; Table 4 nevertheless marks the primary **P1 prediction as “Not met”** under the registered criterion. At equal memory, Table 8 reports GEI solving **62%** of problems on 4k-token prompts versus **36%** for SnapKV and **0%** for StreamingLLM; on 16k-token prompts the corresponding results are **40%**, **6%**, and **0%**. Those benchmark figures are scoped to GSM8K problems 0–49, an eviction budget of **L = 1,024 cache tokens per sequence**, and **n = 50 per cell**, and depend on the tested checkpoints and serving setup.

## Relevance to Our Domain

Godwit adds a new dimension to LLM-serving memory management: instead of only evicting or compressing the KV cache, it can trade model weights for cache capacity during generation. The note is especially useful when designing long-context serving policies, but the irreversible burn and configuration-switch requirements must be validated before deployment.

## Grounding note
Grounding correction — 2026-12-27: Table 4 marks the primary P1 prediction as “Not met” (19,455 observed versus 19,456 registered), despite the one-token difference. The previous wording did not preserve that negative criterion. Table 8's 62/36/0% and 40/6/0% results are scoped to GSM8K problems 0–49, L = 1,024 cache tokens per sequence, and n = 50 per cell.

## References

- Paper: https://arxiv.org/abs/2612.40182
- Code and data: https://github.com/Hossein-j/godwit
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.40182 (citationCount reported as 0)
