---
title: 'TraCT: Disaggregated LLM Serving with CXL Shared Memory KV Cache at Rack Scale'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: TraCT: Disaggregated LLM Serving with CXL Shared Memory KV Cache at
  Rack Scale (arXiv:2612.13607)'
source_url: https://arxiv.org/abs/2612.13607
date: 2026-12-09
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# TraCT: Disaggregated LLM Serving with CXL Shared Memory KV Cache at Rack Scale

## Overview
TraCT is a rack-scale LLM serving system that puts the KV cache of disaggregated prefill/decode workers into **CXL shared memory** instead of shipping KV tensors over the network. Beyond eliminating the KV handoff cost of prefill/decode disaggregation, the shared pool enables rack-scale prefix reuse. The hard part is that today's CXL devices offer neither cross-host atomics nor cache coherence, so TraCT supplies those missing primitives in software.

## Problem Statement
Disaggregated serving (separate prefill and decode workers) improves resource efficiency but forces KV-cache tensor transfers through the network stack between workers. CXL shared memory could remove that transfer and enable cross-host prefix reuse, but current CXL hardware lacks inter-host atomic operations and cache coherence, which rules out naive shared-data-structure designs.

The paper's framing question: *can CXL shared memory replace RDMA as the transport substrate for disaggregated serving, eliminating the network hop entirely?* The data path when it works: prefill workers write KV blocks into CXL memory via **GPU–CXL DMA** and decode workers read them back — no NIC involvement, no host-to-host copies, no network-induced variability (load/store semantics over CXL Type-3 devices).

## Hardware Reality Check (why software is needed)
Current CXL Type-3 memory expanders expose **only raw byte-addressable memory** shared among nodes: no cross-node atomic operations, and **no cache coherence across the full device capacity** — any coherence support is typically limited to small device-specific regions. So metadata updates, access coordination, and visibility of shared state must all be implemented entirely in software. The name encodes the design: KV cache **Tra**nsfer and prefix-aware **C**aching held **T**ogether in one substrate.

## Key Contribution (system parameters)
| Design point | Mechanism |
|---|---|
| Inter-node mutual exclusion | **Two-tiered lock** built for hardware without cross-host atomics |
| Cross-host visibility | **Software-managed visibility protocol** compensating for non-coherent shared memory |
| Pointer-free data structures | **Shared object directory** in CXL memory (no host-local pointers across hosts) |
| Deliverables | General-purpose CXL shared-memory library + **vLLM external KV-cache plugin** |
| Use cases covered | Prefill→decode KV handoff **and** rack-scale prefix reuse unified in one substrate |

## Results
| Workload | Comparison | Outcome |
|---|---|---|
| ShareGPT, 100 concurrent sessions, 1P1D | vs LMCache | **2.6×** lower average TTFT, **3.0×** lower P99 TTFT, **1.9×** higher goodput |
| Agentic workload, 16 concurrent sessions, 2P2D | vs MooncakeStore | **1.4×** request throughput, **3.1×** lower mean TTFT |

## Relevance to Our Domain
This is the concrete datapoint our serving roadmap needed for CXL-based KV sharing: it shows network-free KV handoff is viable at rack scale *if* the software layer supplies locks, visibility, and an object directory. The LMCache/MooncakeStore baselines give realistic expectation ranges for replacing network KV transfer with a shared-memory substrate, and the vLLM external-KV-cache plugin shows the integration surface to prototype against.

## References
- Paper: https://arxiv.org/abs/2612.13607 (published 2026-12-08)
- Authors: Dongha Yoon, Junesoo Kang, Younghoon Min, Hoshik Kim, Sam H. Noh, Jongryool Kim — SK Hynix America (San Jose) + Virginia Tech; work done during internships at SK Hynix America
- Baselines: LMCache, MooncakeStore; serving engine: vLLM (external KV cache plugin)
- Related systems lineage: DistServe (prefill/decode disaggregation), LMCache/Mooncake (network-based cross-node KV reuse), Beluga (CXL memory architecture for KV cache, Proc. ACM Manag. Data 2026), CMPI (MPI over CXL memory sharing, SC'25)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.13607
