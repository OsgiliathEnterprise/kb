---
title: 'KVCC: Compiling KV Cache Optimizations into Production Inference Engines'
diataxis: How-to Guide
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: KVCC: Compiling KV Cache Optimizations into Production Inference Engines
  (arXiv:2612.16243)'
source_url: https://arxiv.org/abs/2612.16243
date: 2026-12-11
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- how-to
---
# KVCC: Compiling KV Cache Optimizations into Production Inference Engines

## Overview
Huang, Liu, Zhang & Jiang (arXiv:2612.16243, cs.LG/cs.DC/cs.PL) tackle the research-to-production gap for KV cache optimizations (methods that alter the shape, data type, or content of an LLM's KV cache). These show big throughput/latency wins in prototypes but rarely land in vLLM or SGLang because (1) researchers face a steep learning curve rewriting methods against engine internals, and (2) every accepted optimization injects bespoke logic into the engine, creating maintenance burden and slowdowns. KVCC is the first complete DSL + compiler + runtime that compiles PyTorch-like KV-cache optimization code into programs running in **unmodified** serving engines.

## Problem
Integration friction is bidirectional: engine teams don't want foreign cache logic in the hot path; researchers can't afford to master each engine's internals per method. Result: promising cache optimizations die in prototype stage.

## How-to: integrate a KV cache optimization with KVCC
1. **Express the optimization in KVCC's PyTorch-like DSL.** The key insight: despite surface diversity, KV cache optimizations decompose into one small set of fundamental operations.
2. **Rely on per-engine primitive plugins.** Each fundamental op is implemented *once* per serving engine as a plugin — no engine source-code changes needed (implemented for vLLM and SGLang).
3. **Compile.** KVCC's compiler lowers the DSL program into engine-executable form targeting the unmodified engine.
4. **Run via the KVCC runtime**, keeping engine teams focused on raw performance per model/hardware while cache researchers iterate on algorithms independently.

## Results
- Evaluated with **14 optimization methods** across diverse workloads and model architectures on vLLM and SGLang.
- Against hand-written integrations of the same methods: **throughput matched or exceeded with 22–631× fewer lines of code**.
- For methods with *no* prior hand-written integration: up to **3.3× higher output throughput** than the engines' baseline behaviour.

## Technical Notes
- The separation-of-complexity argument mirrors classic DSL design: engines own the hardware/model performance axis, KVCC owns the cache-algorithm axis; the op set is the stable interface between them.
- For our serving stack: worth prototyping by re-expressing one existing cache policy (e.g. eviction or quantization variant) in the DSL and diffing throughput against our current vLLM build.

## Relevance to Our Domain
Direct fit for the llm-serving topic: it operationalises the vault's standing observation that KV cache research under-deploys, and gives a concrete plugin/DSL architecture (op decomposition + compiler lowering) we can evaluate for our inference platforms.

## References
- Paper: https://arxiv.org/abs/2612.16243
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.16243 (unreachable at enrichment time)
- Engines: vLLM, SGLang
