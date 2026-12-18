---
title: ODFuse — Observation-Dependent Step Fusion for Tool-Using LLM Agents
diataxis: How-to Guide
domain: ai-machine-learning
topic: agent-architecture
source: 'arXiv: ODFuse: Observation-Dependent Step Fusion for Tool-Using LLM Agents
  (arXiv:2612.28010)'
source_url: https://arxiv.org/abs/2612.28010
date: 2026-12-18
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- how-to
---
# ODFuse — Batch Your Tool Calls Without Acting on Unseen Evidence

## Overview
Jung, Park, Shim and Lee identify a round-trip tax in CodeAct-style agents: the policy must stop and call the runtime **before every operation that depends on an observation**, and vanilla CodeAct stops *after every short code block*, paying a full model-reasoning round each time. Fusing steps is the obvious fix, but **indiscriminate fusion** emits actions before the evidence those actions depend on exists — so prior step-fusion and parallel-tool-call methods degrade or collapse on tasks with unpredictable outcomes. ODFuse ("Observation-Dependent Step Fusion") is a **prompt-only extension of CodeAct** that fuses exactly the operations whose observations are already resolved and defers the rest.

## Problem Statement
Per-step trajectories are the norm, but tool-use traces contain substantial **sequential and independent redundancy**: work whose result is already known (or irrelevant to what follows) gets executed as separate round trips. The design question is which merges are *semantically safe*: safe to fuse iff the operations' observations don't need to condition later actions in the merged step.

## Procedure (How to Apply ODFuse to a CodeAct Agent)
1. **Start from standard CodeAct** (model writes executable code as the action; runtime executes it) — no fine-tuning, no architecture change; ODFuse is added to the prompt only.
2. **Classify planned operations by observation dependency**: an operation is *resolved* if it needs no evidence that hasn't already been observed, and if its (possibly missing) observation doesn't condition any later action in the batch.
3. **Fuse resolved operations into one code step**; emit unresolved ones as normal stop-and-observe steps. The fused step runs without intermediate model reasoning — the savings are the skipped round trips.
4. **Keep the fused step executable as a unit** — the runtime must run it without mid-step replanning; that is precisely the constraint that distinguishes safe fusion from acting on unseen evidence.
5. **Watch the failure mode of the naive alternative.** The comparison point is indiscriminate fusion (batch everything), which is where prior multi-step/parallel-tool methods fail; ODFuse cut **over-fusion events by 86% on average** on the benchmarks where those agents fail most.

## Results
- Benchmarks: **AppWorld + MCP-Universe** (multi-tool benchmarks with long tool-use traces), across **four LLM backbones**.
- **27–78% fewer steps** than vanilla CodeAct; **up to 50% lower per-task cost** in most settings, with only small accuracy changes — the savings come from the agent itself deciding safe merges.
- Mechanistic analysis attributes gains to removing redundant steps while preserving the observation-conditioned structure; accuracy is retained because unresolved dependencies still force stops.

## Relevance to Our Domain
Cost/latency of agent loops is dominated by model round trips per tool call. This is the cheapest known lever — a prompt change, not a retraining or orchestration rewrite — with a crisp safety rule (fuse only observation-resolved steps) that can be encoded in any agent framework's planner. Pair with livelock monitoring: fused steps change loop signatures (fewer, larger tool calls), so progress monitors keyed on (tool, arguments) combinations should be updated alongside.

## References
- Paper: https://arxiv.org/abs/2612.28010
- Method lineage: CodeAct; step-fusion / parallel-tool-call agent literature (paper's baselines).
- Related vault notes: self-induced-livelock harness note (agent-infrastructure), agent-architecture topic.
