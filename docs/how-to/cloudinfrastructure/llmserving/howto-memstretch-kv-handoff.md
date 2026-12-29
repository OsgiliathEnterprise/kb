---
title: Who Moved My Decode Memory? Recovering Lost KV Cache in Disaggregated LLM Serving
diataxis: How-to Guide
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: Who Moved My Decode Memory? Recovering Lost KV Cache in Disaggregated
  LLM Serving (arXiv:2612.41918)'
source_url: https://arxiv.org/abs/2612.41918
date: 2026-12-25
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- how-to
---
# Who Moved My Decode Memory? Recovering Lost KV Cache in Disaggregated LLM Serving

## Overview
MemStretch is a vLLM-based serving system that reduces decode-side KV capacity lost during the prefill-to-decode handoff. It coordinates admission, allocation timing, and KV-transfer behavior through three mechanisms: ReadyFirst, FlexPush, and RailGather.

## Problem Statement
In prefill-decode disaggregation, decode memory can limit batch size and throughput, especially for agentic workloads. Capacity is wasted before allocation when FIFO admission is blocked by an oversized queue head, and again after allocation when early reservations occupy blocks while prefill and KV transfer are still underway but no tokens are being generated.

## Key Contribution
- Uses readiness-aware backfilling so requests ready to decode can proceed without repeatedly bypassing skipped requests.
- Defers decode allocation according to prefill progress while retaining opportunities to overlap KV delivery with computation.
- Distributes KV traffic over decode-side network interfaces and overlaps RDMA transfer with NVLink gathering through bounded relay buffers.
- Implements the combined design in vLLM and evaluates production and public traces across four models.

## Technical Approach and Procedure
1. Apply ReadyFirst to prioritize requests whose decode is ready, with protection against repeated bypassing of skipped requests.
2. Apply FlexPush to delay allocation until useful prefill progress can overlap with KV delivery.
3. Apply RailGather to spread KV traffic across interfaces and overlap RDMA and NVLink gathering without unbounded buffers.
4. Integrate the mechanisms into vLLM and compare wasted decode capacity, request throughput, and TTFT with vLLM-Push.

## Results
- Wasted decode KV capacity falls by 69% on average relative to vLLM-Push.
- Average request throughput increases by 29.2%.
- Mean TTFT decreases by 30.8%.

## Relevance to Our Domain
MemStretch addresses a systems-level memory-handoff problem rather than adding another cache-compression algorithm. It is relevant to capacity planning and throughput optimization in disaggregated serving, particularly when agent sessions make decode memory pressure important.

## References
- Paper: https://arxiv.org/abs/2612.41918
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.41918

## Grounding
Checked on 2026-12-29 against the arXiv abstract page and API record. Results are author-reported and not independently reproduced. Citation-impact and related-work lookups were unavailable.
