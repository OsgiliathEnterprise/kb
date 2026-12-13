---
title: 'DepthPivot: Moving the Prefill-Decode Boundary in LLM Serving'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: DepthPivot: Moving the Prefill-Decode Boundary in LLM Serving (arXiv:2612.07221)'
source_url: https://arxiv.org/abs/2612.07221
date: 2026-12-07
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# DepthPivot: Moving the Prefill-Decode Boundary in LLM Serving

## Overview
DepthPivot generalizes **prefill-decode (PD) disaggregation** along a new axis: instead of handing a request to the decode GPU pool only after the *final* model layer, it moves the handoff boundary to an **intermediate layer** chosen by current load. Prefill GPUs then offload the upper part of prompt computation to decode GPUs, which run those layers interleaved with their ongoing decoding. This attacks the structural imbalance of PD disaggregation: under bursty workloads, prefill GPUs become a queueing bottleneck while decode GPUs keep spare capacity.

## Problem Statement
In standard PD disaggregation, *all* prompt computation runs on the prefill pool. Prior mitigations reorder requests, redirect them, or split prompts **by token** — but none considered splitting a single request across GPU pools **by layer**. Layer-wise splitting is natural for transformers (layer k's activations are a complete handoff state) but had no load-aware controller or scheduler.

## Key Contribution
- First system to split a single request's forward pass across prefill and decode GPU pools **at a dynamic model-layer boundary**.
- An **online controller** that adapts the split layer to the instantaneous load of both GPU pools.
- A **decode-side scheduler** that picks the chunk size for the offloaded prompt layers based on the Time-Per-Output-Token (TPOT) margins of the decode requests already running — protecting existing decode SLOs while borrowing idle capacity.
- Implementation on **vLLM**, source-code release promised.

## Technical Approach
1. Prefill GPUs compute the prompt up to layer k; activations cross to a decode GPU.
2. The decode GPU completes layers k+1…L in chunks sized against the TPOT slack of its active decoding requests (so decoding jobs don't miss their token deadlines).
3. The online controller continuously re-chooses k per request — under prefill pressure, k moves earlier (more offload); when decode pools saturate, k moves back to L (standard PD behavior as the degenerate case).

## Results
Evaluated on production-derived and synthetic traces, two 4-GPU testbeds, models 4B–24B parameters. Across **19 settings**, global SLO attainment improves over the strongest baseline by a **median of 23 and up to 44 percentage points**.

## Relevance to Our Domain
The KB's PD-disaggregation thread (Mooncake-style separation, prefill-decode co-location studies) usually treats the boundary as fixed at layer L. DepthPivot adds *depth* as a third scheduling dimension (alongside time and tokens) and shows load-adaptive layer pivoting yields large SLO gains at modest scale (4-GPU nodes) — directly actionable for vLLM operators on bursty traffic.

## See Also
- `cloud-infrastructure/llm-serving/reference-cents-cost-efficient-token-serving.md`
- `cloud-infrastructure/llm-serving/explanation-statetier-recurrent-state-caching-hybrid-llm.md`

## References
- Paper: https://arxiv.org/abs/2612.07221
- PDF: https://arxiv.org/pdf/2612.07221
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.07221
