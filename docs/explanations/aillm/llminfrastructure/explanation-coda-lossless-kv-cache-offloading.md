---
title: 'Coda: Lossless KV-Cache Offloading for Long-Context LLM Serving via Self-Speculative
  Decoding'
diataxis: Explanation
domain: AI-LLM
topic: LLM-Infrastructure
source: 'arXiv: Coda: Efficient Long-Context LLM Serving via Lossless KV Cache Offloading
  (arXiv:2612.22688)'
source_url: https://arxiv.org/abs/2612.22688
date: '2026-12-15'
keywords:
- knowledge-base
- LLM-Infrastructure
- AI-LLM
- explanations
---
# Coda: Lossless KV-Cache Offloading for Long-Context Serving

*Yikang Yue, Yuqi Xue, Chen Wang, Alaa Youssef, Jian Huang. arXiv:2612.22688 (cs.LG; cs.DC), submitted 2026-12-14.*

## Overview
Long-context inference turns the KV cache into the memory bottleneck, and hierarchical KV caching (spilling KV to host RAM) trades that for a bandwidth bottleneck on the host–GPU link. Prior offloading systems escape the bandwidth wall by *lying* — lossy sparsity or quantization that degrades generation quality. Coda, implemented inside vLLM, shows you can get the bandwidth back **losslessly** by co-designing self-speculative decoding with the KV hierarchy: draft from a small in-GPU KV subset, then pay the full-KV host fetch only once per verification pass.

## Problem Statement
Any lossless offloader must move the complete KV cache across PCIe/C2C at some point; doing it naively per token saturates the interconnect. Any lossy approach (drop or compress KV entries) silently harms token quality, which is unacceptable for agentic workloads where one corrupted tool-call argument cascades. The open problem: a scheduling and memory layout that makes the full-fidelity fetch amortized, bursty-free, and overlapped with compute.

## Key Contribution
- **Self-speculative + hierarchical-KV co-design**: sparse attention over a small GPU-resident KV subset handles drafting; the full KV is loaded from host memory exactly once per verification, making the expensive transfer amortized over a whole draft block.
- A **log-structured KV cache** that groups GPU memory into large page-aligned segments, enabling coalesced DMA transfers at full link bandwidth while keeping draft pages small enough for drafting accuracy.
- A **bandwidth-aware request scheduler** that mixes drafting and verifying requests in the same forward pass, balancing GPU compute time against KV fetch time so fetches stop being bursty.
- **Layer-pipelined KV prefetching** that overlaps host→GPU fetches with computation at layer granularity.

## Technical Approach
The key insight is that speculation changes the *shape* of KV traffic: drafting needs only a small, accuracy-sufficient KV subset; the full cache is needed solely to verify the drafted tokens, and then once. Coda engineers the memory system around that shape — log-structured, page-aligned segments for DMA efficiency; balanced draft/verify batching so the interconnect is fed steadily instead of in spikes; layer-level pipelining so fetch latency hides behind compute. The result is a vLLM engine change rather than a new system, which matters for adoptability.

## Results
- **1.30×–2.79×** token-generation throughput over stock vLLM on H100 NVL (PCIe-attached) and **2.16×–3.44×** on GH200 (NVLink-C2C), across diverse LLMs and long-context workloads.
- **23%–48%** faster than the state-of-the-art *lossless* KV-offloading system — while remaining lossless, unlike lossy competitors.

## Relevance to Our Domain
KV-cache pressure is the defining constraint of long-context agentic serving (huge prompts, tool-heavy multi-turn sessions). Coda is directly actionable for anyone operating vLLM fleets: it demonstrates that the lossy-vs-lossless trade-off for KV offloading was an artifact of single-pass loading, not physics. The scheduler design point — co-batching drafting and verifying work to keep a scarce interconnect saturated but not spiking — generalizes to other memory-system co-designs. Complements the same-day BigRabbit note (expert-cache side of the same memory-scarcity problem).

## References
- Paper: https://arxiv.org/abs/2612.22688
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.22688 (not yet indexed at time of writing — paper is &lt;24h old)
- Related KB notes: BigRabbit local MoE serving (LLM-Infrastructure)
