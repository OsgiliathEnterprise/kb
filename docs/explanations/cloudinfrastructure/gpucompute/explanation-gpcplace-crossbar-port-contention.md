---
title: A Runtime System for Mitigating Crossbar Port Contention on SM-Partitioned
  GPUs
diataxis: Explanation
domain: cloud-infrastructure
topic: gpu-compute
source: 'arXiv: A Runtime System for Mitigating Crossbar Port Contention on SM-Partitioned
  (arXiv:2611.24458)'
source_url: https://arxiv.org/abs/2611.24458
date: 2026-11-19
keywords:
- knowledge-base
- gpu-compute
- cloud-infrastructure
- explanations
---
# A Runtime System for Mitigating Crossbar Port Contention on SM-Partitioned GPUs

## Overview
This paper (GPCPlace) shows that SM partitioning via CUDA Green Contexts does not fully isolate co-located GPU workloads: contention also happens at the crossbar ports linking each Graphics Processing Cluster (GPC) to the L2 cache. A runtime system that dynamically chooses between "spreading" and "packing" workloads across GPCs recovers much of the lost latency.

**Paper details** (verified on arXiv, 2026-11-20): Ziwen Wang, Qi Luo, Kunlin Li, Changxi Liu, Dongsheng Wang, Yun Chen — HKUST (Guangzhou) & Tsinghua University; submitted 18 Nov 2026, 7 pages / 7 figures / 1 table, categories cs.DC (primary) and cs.AR.

## Hardware Model (from paper §II)
NVIDIA GPUs organize SMs into **GPCs**, each containing TPCs of two SMs. An on-chip crossbar connects every GPC to every L2 slice with **one port per GPC** (and one per slice). A GPC port forwards at most one request per cycle and keeps a **separate queue per L2 slice**; when several GPC ports target the same slice, an arbiter round-robins across their queues. Green Contexts allocate SMs at **TPC granularity**, and the driver decides the actual TPCs — on all 14 GPUs tested it **spreads** each workload across GPCs rather than filling one GPC at a time, which is what leaves latency-critical and background workloads co-resident in the same GPCs.

## Motivation Measurement (RTX 4090, paper Fig. 2)
LLM decoding (1 TPC per GPC) + memory-intensive background vecadd, holding total background TPCs constant while varying background TPCs sharing each decoding GPC (0→4):
- Pointer-chase probe latency through the shared port: **193 ns → 386 ns (2.00×)**.
- Decoding step time: **65.9 ms → 159.3 ms (2.42×)**.
- Relative to running alone (33.3 ms/step): **1.98× slowdown** with background in *other* GPCs (L2/DRAM contention alone) vs **4.78×** when sharing GPCs — port queueing roughly doubles the damage beyond the well-known L2/DRAM effect.

## Problem Statement
Green Contexts restrict concurrent workloads to disjoint SMs to avoid scheduling interference, yet latency-critical workloads still slow down. Prior work blamed shared L2/memory bandwidth, but the authors identify a second mechanism: all SMs of a GPC share a single crossbar port to L2, and Green Contexts' spreading policy co-locates background requests with latency-critical ones on the same ports.

## Key Contribution
- Identifies **GPC-to-L2 crossbar port contention** as a distinct interference channel beyond L2/memory sharing.
- Explains the trade-off: *spreading* workloads across GPCs queues latency-critical requests behind background traffic on shared ports; *packing* into separate GPCs avoids queuing but narrows the latency-critical workload to fewer ports, capping bandwidth. Neither policy dominates across workloads and GPUs.
- **GPCPlace**: a runtime that profiles workloads on the target GPU, estimates both slowdowns, and dynamically selects spread vs. pack by hooking kernel launches in the CUDA driver and rewriting SM masks — **no application changes required**.

## Technical Approach
Per-target-GPU profiling feeds slowdown estimators for the two placement policies. A CUDA-driver hook intercepts kernel launches and applies the chosen SM mask, making placement a runtime decision rather than a code change.

## Results
Evaluated on 14 GPUs across 112 workload cases: latency-critical workloads speed up **up to 1.15× on average and 2.38× at the maximum** over Green Contexts, without degrading background throughput.

## Relevance to Our Domain
GPU co-location and interference isolation are central concerns for shared inference fleets and mixed latency-critical/batch clusters (the same theme as our PACER, TailGuard-GDS, and zero-SM NCCL notes). The result warns that SM-level partitioning alone is insufficient isolation, and offers a driver-level placement control that platform teams could adopt.

Two practical notes for adopting Green Contexts, corroborated by official CUDA docs (checked 2026-12-09):
- Green Contexts partition **only SMs and work queues** — not L2 capacity, memory bandwidth, copy engines, clocks or power; disjoint SMs do **not** guarantee concurrent execution or forward progress. Since CUDA 13.1 they are exposed in the runtime API via the execution-context abstraction, and CUDA 13.5 adds balanced work-queue scopes (`CU_WORKQUEUE_SCOPE_GREEN_CTX_BALANCED`) to cut false dependencies.
- Because GPCPlace leaves the **SM count per workload unchanged**, it is designed to compose with existing contention mitigations (SM-count tuning, kernel delaying, memory-access throttling) rather than replace them.

## References
- Paper: https://arxiv.org/abs/2611.24458
- HTML full text: https://arxiv.org/html/2611.24458v1
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.24458
- CUDA Green Contexts docs: https://docs.nvidia.com/cuda/cuda-programming-guide/04-special-topics/green-contexts.html
- NVIDIA blog (Green Contexts vs stream priorities): https://developer.nvidia.com/blog/control-how-your-gpu-shares-work-with-green-contexts/
- Related interference studies cited by the paper: Elvinger et al., "Understanding GPU resource interference one level deeper" (SoCC 2025); Strati et al., Mosaic (arXiv:2610.07504); Yao et al., Beaver (arXiv:2610.02522)
