---
title: 'Presage: Server-Aware Configuration and Predictive Scheduling for LLM Agent
  Serving'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: Presage: Server-Aware Configuration and Predictive Scheduling for
  LLM Agent (arXiv:2611.36851)'
source_url: https://arxiv.org/abs/2611.36851
date: 2026-11-30
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# Presage: Server-Aware Configuration and Predictive Scheduling for LLM Agent Serving

## Overview

Presage is an end-to-end serving system for **LLM agents** — workloads where each query unfolds as a *workflow of dependent inference and tool stages* rather than a single request. It addresses two problems generic LLM schedulers do not see: (1) which agent/model configuration to pick per query, given that latency depends on current server load and model residency; and (2) how to order execution and allocate GPUs while stage durations are uncertain and stage dependencies obscure when each model will next be needed. Across diverse workloads it cuts average end-to-end latency by 10.4–97.1% while improving answer quality by 3.1–80.3% over existing methods.

**Authors/venue**: Botao Zhu, Xiaoyi Fan, Yifei Zhu. arXiv:2611.36851, 27 Nov 2026, cs.DC.

## Problem Statement

Agent serving differs from chat serving in three ways that break standard scheduling assumptions:

1. **Configuration is a decision variable** — different agent and model choices yield different answer quality *and* different resource demands; picking one is a per-query optimization, not a routing table lookup.
2. **Latency is server-state-dependent** — the latency of a chosen configuration changes with load and whether the model is resident in GPU memory (cold vs warm).
3. **The future is partially predictable** — stage durations are uncertain, but *stage dependencies* make it possible to predict which agents will finish soon and when each model's demand will be released by upstream stages.

## How Presage Works

**Configuration adapter (per-query selection).** Combines three components:
- a **graph-based, query-specific quality predictor** that models the agent workflow as a graph of dependent stages;
- a **server-aware latency estimator** that conditions on current load and model residency;
- **efficient Pareto sampling** over candidate configurations to select ones predicted to meet the quality target at low latency.

**Predictive execution (during the run).** Exploits correlations among workflow stages:
- predicts each running agent's **remaining service time** from stage progress, and prioritizes accordingly;
- forecasts **when stage dependencies will release model demand**, using those forecasts to guide GPU allocation and model switching *before* the demand materializes.

## Results

- Average end-to-end latency reduced by **10.4–97.1%** (workload-dependent) over existing methods.
- Answer quality improved by **3.1–80.3%** in the same comparison — the configuration adapter buys quality, not just speed.

## Relevance to Our Domain

Presage is the serving-side counterpart to our agent-workload notes (batch makespan reduction, Evolving Infra): it formalizes *why* agent workloads need their own scheduler — the workflow graph structure gives the scheduler predictive power that single-request serving lacks. The two transferable ideas: (a) treat model switching as a *forecasting* problem driven by dependency release times rather than reactive preemption; (b) make configuration choice a Pareto optimization over predicted (quality, latency) pairs conditioned on server state, instead of static routing. Both are applicable to any multi-model agent platform where GPU residency is the scarce resource.

## References

- Paper: https://arxiv.org/abs/2611.36851
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.36851
