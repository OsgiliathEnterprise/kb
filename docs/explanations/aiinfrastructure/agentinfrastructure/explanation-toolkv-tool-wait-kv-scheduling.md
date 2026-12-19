---
title: ToolKV — Turning Tool-Call Waits into KV-Cache Scheduling Opportunities in
  Agentic LLM Serving
diataxis: Explanation
domain: ai-infrastructure
topic: agent-infrastructure
source: arXiv
source_url: https://arxiv.org/abs/2612.27994
date: 2026-12-19
keywords:
- knowledge-base
- agent-infrastructure
- ai-infrastructure
- explanations
---
# ToolKV: Turning Tool Waits into Scheduling Opportunities for Programmatic Tool-Calling Agents

## Overview
Lei et al. (Dec 2026) attack a specific inefficiency of agentic serving: between model turns, an agent executes tools for long, variable durations while its KV cache squat on the GPU. Keeping the cache starves other requests of memory; naively offloading it delays the agent's next turn. ToolKV exploits the *programmatic* structure of tool-calling agents — the agent's code itself predicts when cached state will be needed — to schedule cache placement and prefetching during tool waits.

## Problem Statement
In programmatic tool calling, agents compose tool invocations into executable programs. Existing serving stacks (e.g., Continuum) treat tool waits as opaque idle time, forcing a retain-vs-offload dilemma for KV caches precisely when GPU memory is most contended.

## Key Contribution
- A serving system that reads the *evolving agent program* to forecast when each cached state will be needed again, and uses the newly appended prompt tokens to decide how much restoration can overlap with ongoing computation.
- Forecast updates as tools execute, combined with recovery and queueing costs, to drive KV placement across CPU/GPU memory tiers.
- Two-stage restoration design: partial bulk prefetch during tool execution, then layerwise transfer during suffix prefill.
- Implemented in vLLM + LMCache.

## Technical Approach
The insight is that agentic workloads leak future-use information through their own control flow: the program being executed states which tool results will feed the next model call. ToolKV turns this into arrival forecasts, and folds those forecasts into a cost model (recovery cost + queueing delay) for tiering decisions. Restoration is split so that the bulk of cache movement hides under tool execution and only the tail overlaps the latency-critical prefill.

## Results
- Mean model-serving time reduced by **34.1–47.9%** relative to Continuum across four arrival rates.

## Relevance to Our Domain
As agent platforms become first-class serving workloads, treating tool calls as request boundaries is the wrong abstraction — they are scheduling opportunities. ToolKV is a concrete data point for AI-infrastructure teams running vLLM/LMCache stacks: exposing program-level intent to the serving layer yields large tail-latency wins without model changes. Pairs naturally with agent-gateway and orchestration design.

## References
- Paper: https://arxiv.org/abs/2612.27994
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.27994?fields=title,citationCount,year
- Related: [[explanation-vllm-2026-release-notes]] (vLLM serving stack), [[explanation-dynamo-pd-disaggregation]]
