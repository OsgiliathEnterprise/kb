---
title: PD Next — Reconciling Prefill and Decode for High-Goodput Sparse-Attention
  MoE Serving
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: arXiv
source_url: https://arxiv.org/abs/2612.26609
date: '2026-12-17'
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# PD Next — Reconciling Prefill and Decode for High-Goodput Sparse-Attention MoE Serving

## Overview
Serving long-context, multi-turn agentic workloads on sparse-attention Mixture-of-Experts models exposes a memory war inside the GPU: static MoE expert weights and persistent KV caches compete for HBM, and in this regime **effective KV capacity — not FLOPs — is the throughput bottleneck**. PD Next is a serving architecture that reconciles the competing disaggregation strategies: it unifies the KV pool across attention and FFN GPUs and preempts expert loading at the CUDA Graph boundary, backed by an analytical model validated without refitting across six workload/SLA settings.

## Problem Statement
Existing deployment strategies each fail a different way under long-context agentic loads:
- **Prefill-Decode (P/D) disaggregation** duplicates expert weights across pools and splits KV capacity.
- **Colocation** stalls decode while prefill runs.
- **Non-pooled Attention-FFN Disaggregation (AFD)** hits an *HBM capacity inversion* on high-HBM, low-precision accelerators: memory stranded in the FFN pool exceeds the attention weights it was meant to save, and custom persistent kernels hard-lock execution choices.

## Key Contribution
- A **hardware- and model-agnostic analysis** of the disaggregation design space yielding:
  - a dimensionless **capacity-inversion law**, `N_F·M_gpu / W_F > 2 + M_res,F / W_F`, predicting when FFN-pool stranding makes AFD counterproductive;
  - a closed-form **Gamma-Poisson routed-expert Roofline** for sparse MoE execution;
  - a **coupled P/D/F steady-state model** evaluated across six workload and SLA configurations, including two slot-limited cases, with no per-setting refitting.
- The **PD Next system**: (i) a Global Unified KV Pool with sparse access spanning all attention and FFN GPUs, plus an optional exclusive host-DRAM tier; (ii) protocol-level preemptive expert sharing at the CUDA Graph boundary via tile-yielding preemption.

## Technical Approach
Rather than engineering one deployment topology, the authors derive laws that say when each topology is viable, then build the system the analysis points to: sharing KV across the whole GPU fleet (attention *and* FFN pools) so no HBM sits stranded, and letting preemption happen at CUDA Graph boundaries so expert weights can be yielded between phases instead of being locked into one pool.

## Results
The steady-state model reproduces goodput/SLA behavior across six settings without refitting, and the capacity-inversion law correctly separates regimes where pooled AFD-style designs beat classic P/D disaggregation for sparse-attention MoE.

## Relevance to Our Domain
- Canonical reference for **GPU fleet planning for agentic LLM workloads**: if you run MoE serving with long contexts, budget for KV capacity pressure, not just FLOPs.
- The capacity-inversion law is a practical pre-flight check before choosing P/D vs AFD topologies on accelerators like low-precision/high-HBM SKUs.
- Complements our serving corpus (disaggregated serving, KV offload, expert offloading) with the first unified analytic treatment coupling P/D/F placement with sparse attention.

## References
- Paper: https://arxiv.org/abs/2612.26609
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.26609?fields=title,citationCount,year
