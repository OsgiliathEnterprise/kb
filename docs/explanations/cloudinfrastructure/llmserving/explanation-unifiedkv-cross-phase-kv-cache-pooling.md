---
title: 'UnifiedKV: Cross-Phase KV Pooling for Disaggregated Sparse LLM Serving'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: UnifiedKV: Cross-Phase KV Pooling for Disaggregated Sparse LLM Serving
  (arXiv:2612.15197)'
source_url: https://arxiv.org/abs/2612.15197
date: 2026-12-10
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# UnifiedKV: Cross-Phase KV Pooling for Disaggregated Sparse LLM Serving

## Overview
Mi, Hong, Lin et al. (11 authors, submitted 2026-12-09) observe that in prefill/decode-disaggregated serving the two phases have **complementary memory demands**: prefill GPUs use little HBM for active prompts (prefix caches can live in host DRAM), leaving substantial HBM available, while native sparse attention makes *decode-side* HBM the capacity bottleneck — the complete KV history must stay resident for future token selections, saturating decode HBM well before compute. UnifiedKV exploits this asymmetry by pooling cold KV pages into otherwise-unused **prefill-node HBM**, co-locating paired prefill and decode GPUs within the same NVLink domain.

## Problem Statement
Conventional PD disaggregation confines all KV caches to decode-side HBM. Existing ways to buy capacity both hurt decode latency: data-parallel attention avoids tensor-parallel KV replication at the cost of higher compute/communication overhead, and host-memory offloading puts slow PCIe transfers on the decode critical path. Neither exploits the idle HBM sitting on the prefill side.

## Key Contribution
- **Cross-phase KV pooling**: hot sparse KV pages stay on decode GPUs; cold pages are pooled in prefill-node HBM, while phase computation remains disaggregated.
- **Per-layer KV block management** decoupling block allocation and reclamation across layers.
- **Capacity-aware scheduling** coordinating persistent decode KV with bursty prefill demand.
- **Dual-granularity caching** with an overlapped NVLink Switch retrieval kernel that hides remote fetches behind local attention.

## Results
Across three frontier sparse-attention MoE models under long-context agentic workloads: SLO-constrained goodput improves **1.49–1.77× over pure-HBM vLLM** and **1.51–1.70× over host-offloading HiSparse**; under stricter latency SLOs UnifiedKV outperforms HiSparse by **up to 5.30×** (arXiv abstract, verified 2026-12-10).

## Technical Approach
Paired prefill/decode GPUs are co-located in one NVLink domain so remote KV fetches traverse NVLink instead of PCIe. A KV manager classifies sparse KV pages hot (needed for upcoming selections) vs cold, keeps hot pages in decode HBM, and spills cold pages into prefill HBM under capacity-aware scheduling; the overlapped NVLink Switch retrieval kernel prefetches remote blocks concurrently with local attention so the cross-phase hop is hidden.

## Relevance to Our Domain
Extends our KV-pooling line (XPool multi-tier pool, KVCompass discovery plane, MosaicKV compression) with a new axis: **using the *other phase's* GPUs as the cold KV tier** over NVLink rather than host DRAM or remote storage — a concrete design point for heterogeneous-infrastructure planning where decode HBM is the scarce resource.

## References
- Paper: https://arxiv.org/abs/2612.15197
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.15197
- Related in vault: `explanation-xpool-multi-tier-kv-pool-sparse-attention-serving.md`, `reference-kvcompass-prefix-cache-discovery.md`
