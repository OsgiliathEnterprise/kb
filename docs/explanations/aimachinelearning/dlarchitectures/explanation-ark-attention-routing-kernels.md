---
title: Not Every Token Deserves Softmax
diataxis: Explanation
domain: ai-machine-learning
topic: dl-architectures
source: 'arXiv: Not Every Token Deserves Softmax (arXiv:2612.06276)'
source_url: https://arxiv.org/abs/2612.06276
date: 2026-12-06
keywords:
- knowledge-base
- dl-architectures
- ai-machine-learning
- explanations
---
# Not Every Token Deserves Softmax

## Overview
Softmax attention and linear attention occupy opposite ends of the memory/recall trade-off because they compare tokens with different, *fixed* kernels: the exponential kernel caches every token (memory grows with length), while the linear kernel compresses the past into a fixed-size recurrent state (cheap but lossy recall). This paper introduces **Attention Routing Kernels (Ark)**, in which a learned router picks the kernel *per token*, per layer and per KV group: tokens that genuinely need exponential attention are retained in the KV cache, the rest are folded into the fixed-size recurrent state, and every query reads both memories.

## Problem Statement
Because the comparison kernel is fixed in both classical designs, neither adapts its computation or memory to the input. Hybrid models that interleave softmax and linear layers still make the choice at the layer granularity, not at the token granularity where the actual variation in "does this token need exact recall?" lives.

## How Ark Works
- **Two memories, one router.** Each token is routed by a learned router to exactly one memory: full attention over a retained KV-cache subset, or fold into a fixed-size recurrent state. Routing is decided independently in every layer and KV group.
- **Every query reads both memories**, so no information is stranded behind the router; the routing split only governs which tokens pay for pairwise attention.
- **Cost profile.** Training combines a linear-time recurrent pass with pairwise attention over retained keys; inference carries the fixed-size recurrent state plus the retained KV entries — so decoding cost scales with the *retained* subset, not sequence length.

## Results
- At 400M–2B parameters, Ark is competitive with Transformers and with softmax/linear hybrid interleaves while storing ~90% less memory than the former and 25–53% less than the latter.
- Long-context decoding speedups follow from the smaller cache: at 64K context, the 2B Ark model runs 1.8× faster than a GLA hybrid and 3.8× faster than FlashAttention-4.
- Code: https://github.com/goombalab/ark

## Relevance to Our Domain
Token-level routing between KV caching and recurrent state is a serving-cost lever: memory footprint drives long-context decode latency and throughput per GPU. It sits at the intersection of the vault's DL-architecture coverage and LLM-serving economics, and offers an architectural middle path between full attention and linear/hybrid models (GLA-style) already discussed here.

## References
- Paper: https://arxiv.org/abs/2612.06276
- Code: https://github.com/goombalab/ark
- Related in vault: [[explanation-dexattention-distributed-sparse-attention]], [[explanation-aggron-agentic-kv-cache-compression]]
