---
title: 'BigRabbit: Right-Sized Batching for Concurrent Local MoE Serving on Consumer
  GPUs'
diataxis: Explanation
domain: AI-LLM
topic: LLM-Infrastructure
source: 'arXiv: BigRabbit: Concurrent Local MoE Serving with Dynamic Right-Sized Batching
  (arXiv:2612.22935)'
source_url: https://arxiv.org/abs/2612.22935
date: '2026-12-15'
keywords:
- knowledge-base
- LLM-Infrastructure
- AI-LLM
- explanations
---
# BigRabbit: Right-Sized Batching for Local MoE Serving

*Nengneng Yu, Peiqing Chen, Yuchen You, Sixian Xiong, Yibo Zhao, Lin Yang, Zaoxing Liu. arXiv:2612.22935 (cs.AI; cs.MA; cs.OS; cs.PF; cs.SE), submitted 2026-12-14.*

## Overview
BigRabbit tackles a rapidly growing scenario: serving large self-hosted Mixture-of-Experts models on consumer GPUs to *concurrent* users and parallel agent swarms. Because MoE weights exceed VRAM, local engines keep an expert cache on the GPU that competes directly with request state for memory, so decode throughput peaks at an *interior* batch size — batching past the peak actually hurts. BigRabbit is an offloaded MoE serving engine whose entire design revolves around finding and holding that sweet spot dynamically.

## Problem Statement
Two failure modes dominate local MoE serving today. Serial execution (batch=1), the naive safe choice, forfeits up to 6.35× decode throughput because it ignores batching gains entirely. Datacenter-style continuous batching, imported from vLLM-class engines, forfeits up to 1.86× because it ignores the expert-cache/VRAM contention that makes bigger batches *slower* once the cache thrashes. Neither strategy can track the optimum as contexts grow and expert reuse patterns shift.

## Key Contribution
- A two-parameter performance model of expert-cache misses that provably yields a *unique* optimal batch size — turning a fuzzy tuning problem into a well-posed optimization.
- An online learner that tracks this optimum without knowing future arrivals or output lengths, with a proof that it approximates an offline clairvoyant schedule.
- A CUDA virtual-memory pool that shifts GPU memory between request state and the expert cache **without copying**, and pauses surplus requests to host memory instead of recomputing them.

## Technical Approach
The three pieces interlock: the performance model predicts, from workload parameters alone, how many experts a batch of given size will need to load; the online learner uses that structure to converge to the right batch size and re-tune as the mix drifts; and the virtual-memory machinery makes the memory split between KV/request state and expert cache a cheap, dynamic reallocation rather than an engine restart. Pausing overflow requests to host (versus preempt-and-recompute) removes the usual penalty for admitting requests you cannot currently serve at peak.

## Results
- Within **1.4%** of decode time of an *offline oracle* that knows all request lengths in advance, across three consumer GPUs and MoE models from 35B to 320B parameters.
- Up to **1.75×** decode throughput over Strata, the fastest open-source baseline.
- **1.13×** faster than tuned Strata — up to 6.58× faster than other local engines — on a multi-agent build task, the flagship concurrent-agent workload.

## Relevance to Our Domain
Local, privacy-preserving serving of MoE models is a core AI-infrastructure topic: the "self-hosted agents on workstations" deployment style makes expert-cache/batching interaction the binding constraint, not FLOPs. The paper is also a clean case study of porting a datacenter technique (continuous batching) to memory-constrained edge hardware and *having it backfire*, plus a rare serving-system result with optimality proofs. Pairs with our KV-cache offloading note on Coda (same submission day, complementary axis: BigRabbit optimizes the expert cache, Coda optimizes the KV hierarchy).

## References
- Paper: https://arxiv.org/abs/2612.22935
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.22935 (not yet indexed at time of writing — paper is &lt;24h old)
- Related KB notes: Coda lossless KV-cache offloading (LLM-Infrastructure)
