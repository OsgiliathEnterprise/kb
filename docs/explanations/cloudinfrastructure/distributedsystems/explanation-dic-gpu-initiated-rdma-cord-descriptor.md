---
title: DIC — Decoupling GPU-Initiated Communication from RNIC Control Interfaces
diataxis: Explanation
domain: cloud-infrastructure
topic: distributed-systems
source: 'arXiv: DIC — Decoupling GPU-Initiated Communication from RNIC Control Interfaces
  (arXiv:2612.28874)'
source_url: https://arxiv.org/abs/2612.28874
date: 2026-12-19
keywords:
- knowledge-base
- distributed-systems
- cloud-infrastructure
- explanations
---
# DIC: Decoupling GPU-Initiated Communication from RNIC Control Interfaces

## Overview
Liu et al. (Dec 2026, 16 pages) propose DIC, a hardware-software boundary change for GPU-initiated RDMA in Mixture-of-Experts inference. Instead of GPU kernels (or host proxy threads) having to speak the RNIC's native work-queue language, they publish a tiny generic request descriptor — and the NIC itself translates it into work-queue entries. This keeps network-specific state out of GPU code while preserving the low latency of GPU-initiated communication.

## Problem Statement
In MoE expert-parallel inference, kernels decide transfer destinations and sizes at runtime, so communication must be GPU-initiated. The two prevailing software paths each hurt: **host proxy threads** add queuing/ownership overhead per request; **GPU-built WQEs** (the IBGDA approach) leak RNIC-specific memory registration keys, queue state and WQE formats into GPU code — a portability and correctness hazard, especially across heterogeneous GPU/NIC stacks.

## Technical Approach
- **CORD descriptor**: the initiator writes a 64-byte *Communication Offloading Request Descriptor* in its own memory — memory handles, offsets, a length, optional synchronization action. Nothing RNIC-specific.
- **NIC-local executor**: translates each CORD into one or two WQEs and submits them to the existing RDMA engine, using the **host send queue as backing storage for the WQE cache**, tracking completions via compact metadata.
- Implemented on a **400 Gb/s FPGA RNIC**, evaluated on up to 16 NVIDIA H20 GPUs.

## Results
- 4-byte put+signal mean RTT (2 GPUs, own RNIC each, same node): **20.3 µs vs 26.4 µs** for the vendor's IBGDA port (−23%).
- With NVLink disabled, combine latency ≈ DeepEP low-latency IBGDA mode at EP8 and EP16.
- Dispatch latency ~5–10% lower than IBGDA at 8–32 tokens/rank; 12.7% higher at EP8 and 6.7% higher at EP16 at 128 tokens/rank (large-batch regime favors native WQE path).
- Normal path needs **no host proxy thread** for submission or completion.

## Relevance to Our Domain
Illustrates where the GPU↔NIC control-plane boundary should sit for disaggregated/expert-parallel serving clusters: pushing a minimal abstract request ABI into the NIC removes vendor lock-in from GPU kernels and eliminates proxy-thread scaling limits. Useful design reference for RDMA-based LLM infrastructure (DeepEP-class collectives, MoE all-to-all, KV transfer).

## References
- Paper: https://arxiv.org/abs/2612.28874
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.28874?fields=title,citationCount,year
- Related: [[explanation-twincore-bitwise-exact-cpu-gpu-moe-serving]], [[explanation-route-sizer-ep-sizing]]
