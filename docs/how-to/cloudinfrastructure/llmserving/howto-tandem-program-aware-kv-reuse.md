---
title: 'Tandem: Keeping Every Agent Program Fast with Program-Aware KV Reuse'
diataxis: How-to Guide
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: Tandem: Keeping Every Agent Program Fast with Program-Aware KV Reuse
  (arXiv:2612.14344)'
source_url: https://arxiv.org/abs/2612.14344
date: 2026-12-10
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- how-to
---
# Tandem: Keeping Every Agent Program Fast with Program-Aware KV Reuse

## Overview
Namboori et al. (10 authors, submitted 2026-12-09) show that agent programs — sequences of interleaved LLM requests and tool calls, many concurrent — stress a KV-reuse regime that serving systems were not built for. Tandem coordinates routing, scheduling and caching with **program-level structure** in mind and backs prefix caches with a **shared write-back CPU KV pool**, so every program in a mixed workload keeps fast KV reuse, not just the cache-friendly ones — while supporting differentiated service classes (e.g. Premium/Standard) with different latency objectives.

## Problem Statement
When a serving system reuses KV across calls, its scheduling decisions (eviction, batch formation) are typically blind to the program that issued the calls. Programs whose working sets happen to be popular get fast reuse; others thrash — so *fairness of reuse* becomes the hidden bottleneck for agentic traffic.

## When to use this
Your serving layer runs concurrent agent programs (coding agents, multi-agent systems, tool-calling loops) and tail latency is set by the programs that keep missing their prefix cache, even though their KV was computed moments ago.

## Procedure (as proposed by the paper)
1. **Expose program structure to the scheduler.** Treat calls as belonging to programs with service classes, not as independent requests.
2. **Share one ordering rule between router and instance schedulers: uncached prompt length divided by service-class weight.** The router anticipates scheduler decisions when placing programs; higher-weight classes (e.g. Premium) get precedence without strict priority, and scarce prefill capacity goes where reuse would otherwise fail.
3. **Back prefix caches with a shared write-back CPU KV pool.** KV blocks evicted from GPU HBM are written back to a CPU-side pool shared across instances rather than dropped, making reuse cheap and long-lived.
4. **Make reuse decisions at prefix granularity against the shared pool**, so a request hitting another instance's evicted KV still gets a hit.
5. **Evaluate under mixed programs**, measuring reuse rates across *programs* (not just aggregate hit rate) — the paper's central metric.

## Expected Results
On two coding-agent traces and two LLMs at high load: Tandem reduces **maximum program completion time by factors of 1.8–4.9** and the **age of the oldest unfinished program by 1.7–7.7×**, while completing **3–65% more programs** than the best baseline for each metric (arXiv abstract, verified 2026-12-10). Gains concentrate on the previously slow programs.

## Caveats
- Write-back pool adds CPU DRAM capacity and coherence overhead — size the pool against working-set measurements first.
- Program/service-class weights are policy inputs; misweighting them starves low-priority programs.

## References
- Paper: https://arxiv.org/abs/2612.14344
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.14344
- Related in vault: `explanation-unifiedkv-cross-phase-kv-cache-pooling.md`, `explanation-callo-invalidated-kv-speculative-decoding.md`, `explanation-batch-makespan-llm-agent-workloads.md`
