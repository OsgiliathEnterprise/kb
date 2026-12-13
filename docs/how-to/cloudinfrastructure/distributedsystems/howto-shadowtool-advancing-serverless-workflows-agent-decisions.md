---
title: 'ShadowTool: Advancing Serverless Workflows Ahead of Agent Decisions'
diataxis: How-to Guide
domain: cloud-infrastructure
topic: distributed-systems
source: 'arXiv: ShadowTool: Advancing Serverless Workflows Ahead of Agent Decisions
  (arXiv:2612.04925)'
source_url: https://arxiv.org/abs/2612.04925
date: 2026-12-04
keywords:
- knowledge-base
- distributed-systems
- cloud-infrastructure
- how-to
---
# ShadowTool: Advancing Serverless Workflows Ahead of Agent Decisions

## Overview

ShadowTool is a runtime that turns **advance (speculative) tool computation** into fewer model decisions and lower token cost for LLM agents running computational workflows on serverless platforms. Instead of waiting for the agent to request each tool, it predicts tool dependencies from serverless runtime observations, runs multiple computation steps *ahead* without intervening model decisions, and delivers the completed results together before the next model request — so the agent receives results ahead of its anticipated calls.

## Problem Statement

LLM agents execute computational workflows by calling tools on serverless platforms. Every model decision between tool calls costs latency (round-trips) and tokens (re-processing context). Naive speculative execution can hide tool *latency*, but if results are only returned after they match an agent request, the intermediate decisions — and their token costs — are preserved. The gap: speculation that saves wall-clock time but not interaction rounds or tokens.

## Key Contribution

- A runtime that **predicts tool dependencies from serverless runtime observations** (what has been executed reveals what comes next).
- **Advances multiple computation steps without intervening model decisions**, collapsing a chain of agent→tool→agent round-trips.
- **Delivers completed results together before the next model request**, reducing both interaction rounds and token consumption.
- **ShadowBench**, a 524-task evaluation suite for measuring advance-execution systems.

## Technical Approach

The runtime observes serverless execution to infer dependency structure between tool calls. When it can predict the next steps with confidence, it speculatively executes them ahead of the agent's anticipated requests and batches the finished results for delivery at once. The design goal is explicit: convert *advance computation* into *fewer model decisions*, not just hidden latency — each avoided model decision avoids re-processing the full context.

## Results

Evaluated against state-of-the-art systems and controlled baselines on ShadowBench (524 tasks):

- vs **serial ReAct**: −47.1% mean task time, −72.9% token consumption
- vs **Batch ReAct**: −28.0% mean task time, −35.9% token consumption
- Under **Poisson arrivals** (simulating production resource contention): up to −56.9% mean end-to-end latency vs PASTE-like speculative execution

## Contrast with PASTE (the "PASTE-like" baseline)

The 56.9% figure is measured against **PASTE** ([arXiv 2603.18897](https://arxiv.org/abs/2603.18897), Sui et al., Mar–Jun 2026), the closest prior system — and the contrast explains ShadowTool's design goal:

- **PASTE** predicts *concrete future tool invocations from recurring agent patterns* and executes them speculatively while the LLM is still generating; speculative results are isolated until confirmed by the model, and tool execution is jointly scheduled with returning LLM sessions so the bottleneck doesn't shift to the GPU. It cuts average task completion time by 43.5% and observed tool latency by 1.8x across deep-research, coding, and scientific-agent workloads — but it optimizes **latency on the critical path**: results are still returned only after matching agent requests, so the intermediate model decisions (and their token costs) are preserved.
- **ShadowTool** predicts *tool dependencies from serverless runtime observations* (what has already been executed reveals what comes next) and batches completed results for delivery before the next model request — collapsing the decisions themselves rather than hiding their latency. Under Poisson arrivals (production resource contention), that is worth up to −56.9% mean end-to-end latency over PASTE-like speculation, because each avoided model decision avoids re-processing the full context.

In short: PASTE = pattern-driven prediction, latency lever; ShadowTool = observation-driven dependency prediction, token/rounds lever.

## Relevance to Our Domain

A concrete pattern for the KB's agent-infrastructure + serverless coverage: **speculative tool execution as a token-cost lever**, distinct from the latency-only speculation studied elsewhere (cf. Speculative Macro Commit). The dependency-prediction-from-observations mechanism is portable to any multi-step agentic workflow on FaaS, and the 524-task ShadowBench gives a reusable evaluation harness for agent-serving optimizations.

## References

- Paper: https://arxiv.org/abs/2612.04925
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.04925
- PASTE — Parallelizing Tool Execution and LLM Generation for Low-Latency Agent Serving (comparison baseline): https://arxiv.org/abs/2603.18897
