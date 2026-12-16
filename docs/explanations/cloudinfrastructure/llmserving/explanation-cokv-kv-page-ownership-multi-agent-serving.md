---
title: CoKV — KV Page Ownership for Multi-Agent Serving under Data-Parallel Attention
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: CoKV: Accelerating Multi-Agent Serving with KV Page Ownership (arXiv:2612.23532)'
source_url: https://arxiv.org/abs/2612.23532
date: 2026-12-16
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# CoKV — KV Page Ownership for Multi-Agent Serving under Data-Parallel Attention

## Overview
Data-parallel attention (DP attention) decouples request scheduling from tensor parallelism so a serving engine can place each prefill request on any rank in a TP×DP group — exactly what agentic pipelines want, since a workflow fans out many shared-prefix calls (tool schemas, skills, memory files) at a branching point. But the KV cache breaks the decoupling: pages written as a side effect of DP placement are pinned to whichever rank produced them. CoKV restores the full scheduling freedom by making every KV page *collectively visible* with a single accountable owner.

## Problem Statement
Two coupling effects strangle DP attention under prefix reuse: (1) a prefix hit must be routed back to the rank that originally wrote those pages, pulling the scheduler back toward rank affinity; and (2) per-rank page pools fragment capacity, forcing extra cache misses and host offload for pages that another rank already holds.

## Key Contribution
- **Directory/storage split**: a consistent per-rank replica of a page *directory* tracks KV blocks globally, while the page *storage* keeps exactly one owner per page — visibility is decoupled from physical placement.
- **Owner-driven redistribution**: when a request needs pages stored on another rank, the owner loads them into the NVLink scale-up domain for fast redistribution — no PCIe round-trip to host.
- **Cross-rank dedup**: shared prefixes that would otherwise be materialized on every rank are stored once per page, with the host-tier offload path extended to cross-rank pages.
- **Scheduler freed from KV affinity**: placement decisions are made for load balancing, not cache archaeology.
- **Results**: on GLM-5.3 coding-agent traces over eight B200 GPUs, up to 37% higher prefill throughput and up to 5× lower p95 TTFT versus rank-affinity baselines (SGLang HiCache, LMCache, and the no-offload engine), with comparable GPU memory and no extra hardware.

## Technical Approach
CoKV's invariant is simple: every rank *knows about* every page, one rank *owns* each page. Directory consistency gives all ranks a hit/miss answer locally; ownership gives a single source for loading pages into NVLink for redistribution. Because the directory is small metadata, full replicas per rank are affordable, while the expensive page bytes avoid replication. This directly attacks the PCIe wall (which the same group's SLED quantified at ~5% achieved bandwidth) by keeping redistribution in the NVLink domain and pooling PCIe bandwidth for true capacity instead of affinity-induced misses.

## Results
- Prefill throughput: up to +37% over rank-affinity baselines.
- p95 TTFT: up to 5× reduction.
- Evaluated on real coding-agent traces (GLM-5.3), 8×B200, TP8×DP8.

## Relevance to Our Domain
Directly extends our LLM-serving stack notes (SLED PCIe offload, MMRRT tiered KV routing, SGLang DP attention): the ownership-directory pattern is the serving-side answer to multi-agent shared-prefix storms, and another instance of the recurring KB theme — *make data collectively visible, keep one accountable owner* (cf. ledger-centric control planes, TAME governance wrappers).

## References
- Paper: https://arxiv.org/abs/2612.23532
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.23532
- Related: SLED (arXiv:2601.21537), SGLang DP attention
