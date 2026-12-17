---
title: A Roofline Analysis of Communication in Distributed LLM Inference
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: arXiv
source_url: https://arxiv.org/abs/2612.26201
date: 2026-12-17
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# A Roofline Analysis of Communication in Distributed LLM Inference

## Overview
The classical Roofline model bounds attainable performance by compute and memory bandwidth — but in distributed LLM inference, **network communication changes both the ceiling and the value of local optimizations**. This paper extends Roofline to model computation, memory access, and network communication *jointly*, deriving resource demands from tensor partitioning, communication patterns, and data dependencies. The headline finding: conventional compute–memory Rooflines can overestimate optimization headroom by 5–10× for Llama-8B projections once collective communication is included.

## Use as a reference card

| Scenario | Finding | Practical implication |
|---|---|---|
| Llama-8B attention/FFN projections | Including collective communication tightens the performance ceiling by **5.1–10.4×**; measured fraction-of-ceiling jumps from 7–15% to ~74% | Your kernel is likely near-optimal already; the bottleneck is the interconnect, not the kernels |
| Kimi-K3 MoE expert output return | **Combining expert outputs before transmission doubles the receive-port ceiling**; measured throughput exceeds the theoretical limit of separate expert returns | Aggregate at the expert side, not the router side — one message beats N |
| MoE dispatch with explicit packing/layout | Stage barriers require **≥3× the bandwidth** to saturate the ceiling vs. full overlap (single-pass memory accounting); GLM/DeepSeek routing-trace replays show median factors **5.07 / 4.56** | Barrier-synchronized dispatch is bandwidth-bound far earlier than overlap-based estimates suggest |

## How the model works
1. Derive per-stage **resource demands** from the tensor partitioning scheme (TP/PP/EP/DP layout), the communication patterns it induces (all-reduce, all-to-all, P2P KV transfers), and the data dependencies between stages.
2. Compute **performance ceilings** per resource (FLOPs, HBM bandwidth, NIC port bandwidth) and identify **bottleneck transitions** — where a stage moves from compute-bound to memory-bound to network-bound as batch/sequence/expert-count scales.
3. Compare measured throughput against the *joint* ceiling. A low fraction-of-ceiling under a compute-memory roofline may look like big headroom; under the communication-aware roofline the same measurement is already near the true limit.

## When to consult this
- Before investing in kernel micro-optimizations: check the communication-aware ceiling first — 7% of a phantom ceiling means nothing.
- Designing MoE dispatch/combine layouts: overlap vs. barrier scheduling changes the bandwidth needed to hit the ceiling by 3–5×.
- Sizing interconnect (NVLink/InfiniBand ports) for disaggregated prefill/decode or EP clusters.

## Relevance to Our Domain
Pairs with the KB's LLM-serving notes on prefill/decode disaggregation, KV traffic reduction, and decode scheduling: those works optimize *within* the infrastructure envelope this paper *defines*. The communication roofline is the right first tool for capacity-planning GPU inference clusters and for sanity-checking claims of "X% headroom remaining".

## References
- Paper: https://arxiv.org/abs/2612.26201 (cs.PF, cs.DC; submitted 2026-12-16)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.26201?fields=title,citationCount,year
