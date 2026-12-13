---
title: 'CENT$: Cost-Efficient Token Serving at Scale'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: CENT$: Cost-Efficient Token Serving at Scale (arXiv:2612.07902)'
source_url: https://arxiv.org/abs/2612.07902
date: 2026-12-07
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# CENT$: Cost-Efficient Token Serving at Scale

## Overview
CENT$ (CENTS — Cost-EfficieNt Token serving at Scale) is a **remote KV caching system** that co-designs CXL-hybrid-memory hardware with serving software to make terabyte-scale shared KV pools affordable. The economic tension it targets: KV reuse in agentic serving shifts cost from compute to *retaining and retrieving huge context*. DRAM-backed caches are fast but expensive in capacity and power; SSD-backed caches are cheap but pay retrieval and host-side I/O overheads. CENTS positions CXL-attached hybrid memory in between, and manages the device's limited DRAM as an explicit **staging space** whose lifecycle tracks prefix retrieval and GPU-transfer completion.

## System Specification
| Element | Design choice |
|---|---|
| Hardware | CXL-hybrid memory device (DRAM + cheaper capacity tier) as remote KV store |
| Device DRAM role | Explicit staging buffer, not a cache tier with its own policy |
| Staging lifecycle | Allocated on prefix retrieval, released on GPU transfer completion |
| Coordination | Joint KV placement + device-side staging + GPUDirect RDMA transfers |
| Pool scale | Terabyte-scale shared KV pool with small DRAM footprint |

## Measured Performance
Throughput retained vs. a DRAM-only cache (fraction of DRAM-only throughput):

| Workload | Retained throughput |
|---|---|
| Opus 4.5 coding-agent traces | 82.7% |
| Kimi-K2 coding-agent traces | 95.2% |
| LMSYS-Chat-1M | 75.5% |

Head-to-head on the chat workload: **1.70×** the throughput of optimized software-managed DRAM-SSD caching and **2.04×** of SSD-backed caching.

## Key Parameters & Mechanisms
- **Staging-space discipline**: the crucial design decision — device DRAM holds only in-flight prefixes (retrieved-but-not-yet-transferred), eliminating DRAM capacity contention between steady-state data and transfer buffers.
- **GPUDirect RDMA** on the transfer path avoids host CPU bounce, which is where SSD-backed designs lose most of their throughput.
- Workloads evaluated include real coding-agent (multi-turn, long-prefix) traffic — the regime where KV reuse pays off most and pool sizes reach the TB scale.

## Relevance to Our Domain
Complements the KB's KV-tiering notes (SSD prefetch, KV pool offloading, cross-node KV transfer). CENTS is the reference point for **CXL-based KV pooling**: when comparing DRAM/SSD/CXL options for multi-tenant prefix caches, its retention numbers and the staging-lifecycle insight are the lookup values. Authors: Jang, Song, Min, Park, Kim, Noh, Kim.

## See Also
- `cloud-infrastructure/llm-serving/explanation-statetier-recurrent-state-caching-hybrid-llm.md` (same-run note: state caching for hybrid models)
- `cloud-infrastructure/llm-serving/explanation-depthpivot-layerwise-prefill-decode-split.md` (same-run note: PD disaggregation)

## References
- Paper: https://arxiv.org/abs/2612.07902
- PDF: https://arxiv.org/pdf/2612.07902
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.07902
