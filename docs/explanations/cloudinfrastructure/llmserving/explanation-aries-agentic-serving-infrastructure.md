---
title: 'Aries: Rethinking AI Cloud Infrastructure for Agentic Serving Systems'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: arXiv
source_url: https://arxiv.org/abs/2607.29069
date: 2026-07-31
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# Aries: Rethinking AI Cloud Infrastructure for Agentic Serving Systems

## Overview

Aries is a full-stack experimentation framework for studying how autonomous agents actually run on cloud infrastructure. Where classic LLM serving is a one-shot request-response exchange, agentic workloads couple repeated inference with persistent context and sandboxed tool execution — a fundamentally different systems problem. Aries separates task semantics from execution configuration, reconstructs end-to-end agent trajectories with correlated system telemetry across components, and provides a consistent interface for stateful tool execution over heterogeneous sandbox substrates. The paper pairs open-harness experiments with production traces from a commercial agent platform to ground its findings in real behavior.

## Problem Statement

- Conventional LLM serving infrastructure and its metrics (tokens/sec, request latency) do not capture agentic workloads, which interleave inference with long tool-execution phases
- Low-level systems research on agents has lacked reproducible experimentation: task semantics and execution config are entangled, and cross-component telemetry is not correlated
- Sandbox state management for tool execution has no well-understood cost model
- No public bridge between academic agent benchmarks and production agent behavior

## Key Contribution

- **Full-stack experimentation framework**: decouples task semantics from execution configuration, so one benchmark can run under many infrastructural configurations
- **Trajectory-level observability**: reconstructs cross-component agent trajectories with correlated system telemetry, enabling analysis of the whole agent loop rather than individual requests
- **Unified sandbox interface**: stateful tool execution exposed consistently across heterogeneous sandbox substrates
- **Production grounding**: experiments on open agent harnesses are complemented by traces from a commercial platform

## Results

Three findings from open-harness and production-trace experiments:

1. **Token-centric metrics miss non-inference bottlenecks** — the dominant cost of agentic workloads is often not token generation
2. **Context retention has diminishing returns** — keeping additional context yields decreasing accuracy benefits while reducing serving capacity
3. **Sandbox workloads are bursty** — tool sandboxes alternate long idle periods with short resource bursts; snapshot-based state management makes aggressive suspension expensive

A complementary security analysis shows the sandbox attack surface must be reduced for agent-native serving to be safe.

## Quantified findings (added 2026-12-14, verified against arXiv HTML)

- **Tool/harness overhead dominates the critical path**: tool execution accounts for **13–48% of total latency** across datasets/harnesses (48% for Hermes Agent on Terminal-Bench 2); the harness itself spends up to 9% of end-to-end time on orchestration; voice-mode tasks add 7.5–11.5% for voice processing. Tool-call latencies have a severe long tail spanning multiple orders of magnitude.
- **Trajectory state amplification**: under a fixed 25 GB KV budget (Qwen3.6), average agent context reduces maximum resident concurrency from **>176 to 40 requests — a 4.4× capacity reduction** vs. conventional inference.
- **Context sufficiency is task-dependent**: OpenClaw on DeepResearch Bench peaks at 95% success at 160K context; Terminal-Bench 2 and SWE-Bench Pro plateau or degrade beyond small/mid windows. Memory pressure caps effective batching (median 22 concurrent requests under a 32-session backlog; p95 queueing delay 7.9 s).
- **Sandbox elasticity economics**: sandboxes are idle >80% of the time (CPU) and >50% (memory); tearing down sandboxes after each tool call cuts instance cost by 65%, but repeated snapshot C/R pushes total customer cost to **4.9×** the persistent baseline — a false choice today's pricing forces; an ideal mechanism could cut total cost ~**3×** vs. always-on.
- **Experimental setup**: harnesses OpenHands, Hermes Agent, OpenClaw; benchmarks SWE-Bench Pro, Terminal-Bench 2, DeepResearch Bench; Qwen3.6-35B-A3B-FP8 served by SGLang on a single H100 (94 GB HBM); production traces from 10 LLM-serving instances + 100 agent sandboxes over an 8-hour workday.

## The Proposed Vision

The paper argues for agent-native serving systems built around:

- **Trajectory-level metrics** instead of request-level token metrics
- **Adaptive context management** that trades capacity against accuracy deliberately
- **Elastic sandbox resource management** matched to the idle/burst pattern
- **Minimized sandbox attack surfaces** as a first-class design constraint

## Relevance to Our Domain

This paper is a strong signal that "LLM serving" and "agent serving" are becoming distinct infrastructure categories. The metric shift (request → trajectory) matters for anyone building agent platforms: capacity planning, SLOs, and cost accounting all change when the unit of work is a multi-step trajectory with embedded tool calls. The bursty-sandbox finding has direct cost implications for cloud deployments — over-provisioning sandboxes for burst peaks wastes capacity during idle phases, while snapshot-based suspension has a real performance tax. The production-trace methodology (open harnesses + commercial platform traces) is a template for grounding agent systems research in reality.

## References

- Paper: https://arxiv.org/abs/2607.29069
- PDF: https://arxiv.org/pdf/2607.29069
- HTML: https://arxiv.org/html/2607.29069
- Published: ACM Symposium on Cloud Computing 2026 (Vol. 2) — https://dl.acm.org/doi/10.1145/3828161.3857887
- Lab page: https://hyscale-lab.github.io/research/llm-agentic/aries/
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2607.29069
