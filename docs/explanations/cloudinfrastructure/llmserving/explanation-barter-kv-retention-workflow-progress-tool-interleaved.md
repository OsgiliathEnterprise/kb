---
title: 'Barter: Trading KV Retention for Workflow Progress in Tool-Interleaved LLM
  Serving'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: Barter: Trading KV Retention for Workflow Progress in Tool-Interleaved
  LLM (arXiv:2611.36233)'
source_url: https://arxiv.org/abs/2611.36233
date: 2026-11-30
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# Barter: Trading KV Retention for Workflow Progress in Tool-Interleaved LLM Serving

## Overview

Barter is a serving system for **tool-interleaved** (agentic) LLM workloads — where each job alternates between inference stages and external tool executions. Its contribution is making two decisions jointly at every scheduling point: *which request to serve next* and *which retained KV state to reclaim*. Evaluated on sequential coding-agent workflows, it cuts P90 job completion time by 3.8–19.5% relative to Continuum across all tested tool-wait conditions. (11 pages; arXiv:2611.36233, cs.DC, 26 Nov 2026.)

## Problem Statement

In tool-interleaved serving, delays across dependent calls accumulate in end-to-end job completion time (JCT). The tension:

- **Retaining KV state during tool waits** avoids recomputing earlier context when the workflow returns — but it occupies GPU memory that other workflows need to make progress.
- Under contention, serving one request may therefore require **reclaiming another workflow's retained state**.
- The hard part: you must balance *current progress* against *future recomputation cost* while tool-return times and subsequent calls are still unknown — the scheduler cannot see what the displaced workflow will need next.

## Technical Approach

Barter decides by comparing, for each candidate action, the **progress it enables** against the **cost of displacing state that other workflows need**:

- Inputs: the known context (what is resident) plus *observed* workflow and tool histories (empirical distributions of tool-return times and follow-on call patterns).
- Decision: either select a different request to serve, or continue current execution — when reclamation would be too costly relative to the progress gained.
- This makes KV retention an explicit currency in scheduling: state is *traded* (bartered) between workflows rather than evicted by a static policy.

## Results

Trace-driven evaluation on sequential coding-agent workloads at five arrival rates, with medium, long, or variable tool waits:

- **P90 JCT reduced by 3.8–19.5%** relative to Continuum in *all* tested conditions.
- Mean-JCT effects depend on workload and arrival rate (not uniformly positive).
- In the **variable-wait** condition — the realistic case where tool latencies are unpredictable — *both* P90 and mean JCT improve at every arrival rate.

## Relevance to Our Domain

- The agent-workload serving line in our KB (Presage, batch makespan reduction, Evolving Infra) has focused on scheduling *compute*; Barter adds the **memory-residency** dimension specific to tool pauses — the KV cache is the state that makes agent workflows different from chat.
- Complements our *KV cache eviction policy study* reference: where static policies (LRU/FIFO/etc.) decide what to evict, Barter decides *when* eviction serves workflow progress, using observed tool-return statistics as the forecast.
- The "progress vs displacement cost" framing is a clean generalization of speculative/lookahead scheduling to settings where the future demand is only statistically known.

## References

- Paper: https://arxiv.org/abs/2611.36233
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.36233
- Related KB notes: [Presage agent serving](explanation-presage-agent-serving-predictive-scheduling.md), [Batch Makespan for LLM Agent Workloads](explanation-batch-makespan-llm-agent-workloads.md), KV Cache Eviction Policy Study
