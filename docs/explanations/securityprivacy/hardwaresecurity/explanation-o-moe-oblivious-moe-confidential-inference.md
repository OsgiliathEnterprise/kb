---
title: O-MoE — Oblivious Mixture-of-Experts in Confidential LLM Inference
diataxis: Explanation
domain: security-privacy
topic: hardware-security
source: arXiv
source_url: https://arxiv.org/abs/2612.25731
date: '2026-12-17'
keywords:
- knowledge-base
- hardware-security
- security-privacy
- explanations
---
# O-MoE — Oblivious Mixture-of-Experts in Confidential LLM Inference

## Overview
Mixture-of-Experts LLMs are so large that serving them routinely offloads expert weights to CPU DRAM — but in a confidential-computing deployment, that offload creates a leak the TEE itself cannot plug: the untrusted host observes the **input-dependent access pattern** to expert weights, and prior work has already used those traces to extract private prompts and responses. O-MoE is the first oblivious inference framework for MoE models across a heterogeneous CPU-GPU confidential stack, closing that access-pattern channel while serving production 80B–400B MoE models.

## Problem Statement
Confidential VMs (AMD SEV-SNP) and confidential GPUs (NVIDIA H100 CC) encrypt memory from the host, but they do not hide *which* memory is touched when. Because MoE routing selects experts per token, the expert-weight access trace encodes token content. Standard ORAM mitigations are too expensive for the hot path, and decoding single tokens makes "just load all experts" infeasible.

## Key Contribution
- **Oblivious routing kernel**: performs byte-level expert indexing with SIMD vector instructions so the routing step itself emits no data-dependent accesses; fused with the FFN computation so routed expert-weight slices are consumed directly from cache, minimizing DRAM traffic.
- **Stash-free square-root ORAM for decode**: adapts √-ORAM to read experts directly without materializing a stash during single-token decoding, reusing the same routing kernel for reshuffling.
- **Production integration**: integrated into SGLang, serving 80B–400B parameter MoE models with expert weights resident in an AMD SEV-SNP confidential VM and attention weights on an H100 in confidential computing mode.

## Technical Approach
The design insight is co-designing obliviousness with the memory hierarchy: SIMD byte-indexing makes routing constant-time at the cache-line level; kernel fusion means routed weights never round-trip DRAM twice; and the ORAM variant avoids the stash (a well-known √-ORAM practicality killer) by folding reshuffling into the existing oblivious routing pass.

## Relevance to Our Domain
- Sets the threat model for anyone running **MoE serving on confidential infrastructure**: TEE encryption ≠ TEE access-pattern protection, and expert offload is the leaky seam.
- Practical data point for confidential-AI architecture decisions (SEV-SNP + H100 CC heterogeneous stacks, SGLang integration) relevant to regulated-industry LLM deployments.
- Complements the serving corpus (expert offloading, KV residency) with the privacy dimension: obliviousness overhead is now a first-class serving cost term.

## References
- Paper: https://arxiv.org/abs/2612.25731
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.25731?fields=title,citationCount,year
