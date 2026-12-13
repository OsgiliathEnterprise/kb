---
title: 'Run Exact, Rest Compressed: Slot-Efficient Recurrent State Caching for Hybrid
  LLM Serving'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: Run Exact, Rest Compressed: Slot-Efficient Recurrent State Caching
  for Hybrid (arXiv:2612.07603)'
source_url: https://arxiv.org/abs/2612.07603
date: 2026-12-07
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# Run Exact, Rest Compressed: Slot-Efficient Recurrent State Caching for Hybrid LLM Serving

## Overview
Hybrid language models replace most attention layers with linear-attention or state-space layers that carry a **fixed-size recurrent state**. In serving, that state becomes the scarce resource: prefix caching needs *copies* of it, and today's engines face a dilemma — reserve several full-precision state slots per request (concurrency caps out while memory sits idle) or compress the running state (costing up to **11 points of reasoning accuracy**). StateTier resolves the dilemma by observing that the two uses of the state deserve two precisions: **run exact (fp32), rest compressed (int8)**.

## Problem Statement
The accuracy-vs-concurrency trade-off in hybrid-model serving comes from applying one precision policy to two functionally different states:
- a **running state**, rewritten at every token, whose rounding errors *accumulate* in proportion to a head's memory length;
- a **resting state**, a snapshot or cached prefix copy, rounded only once.

## Key Contribution
- A **precision-splitting insight** backed by theory: the authors prove the recurrence *contracts* the one-time rounding error of a resting state and bound it per output channel, provided quantization is applied along the **value axis**.
- **StateTier**: each request owns exactly one fp32 running state; every resting copy (snapshot, prefix-cache entry) is an on-demand int8 checkpoint.
- An **elastic memory pool** shared by running states, int8 checkpoints, and the residual KV cache — no static memory split to tune, no calibration data required.

## Technical Approach
Because the error proof applies only to single-rounding (resting) states, quantization is restricted to copies; the hot path stays exact, so accuracy is by construction that of fp32 serving. Allocation is demand-driven, so concurrency is limited by *actual* live-state footprint rather than by worst-case slot reservation. The shared elastic pool lets decode-heavy (KV-heavy) and prefill-heavy (checkpoint-heavy) requests borrow from each other's unused capacity.

## Results
On production hybrid models from **two architecture families**, StateTier preserves fp32 accuracy while delivering **up to 2.2× the serving throughput** of the best exact configuration of SGLang — with no calibration data and no memory split to tune.

## Relevance to Our Domain
As Mamba/hybrid-attention models enter production serving (the KB tracks linear-attention record-deletion, KV compression, and serving engines), the *state-slot* problem becomes as important as the KV-cache problem. StateTier's run-exist/rest-compress rule and value-axis quantization condition are concrete, transferable design rules for any hybrid-model cache manager.

## See Also
- `cloud-infrastructure/llm-serving/reference-cents-cost-efficient-token-serving.md`
- `cloud-infrastructure/llm-serving/explanation-depthpivot-layerwise-prefill-decode-split.md`

## References
- Paper: https://arxiv.org/abs/2612.07603
- PDF: https://arxiv.org/pdf/2612.07603
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.07603
