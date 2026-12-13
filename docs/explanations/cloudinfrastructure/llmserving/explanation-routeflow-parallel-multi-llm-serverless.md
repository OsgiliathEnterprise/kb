---
title: Dependency-Aware Task Decomposition and Parallel Multi-LLM Execution on Serverless
  Workflows
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: Dependency-Aware Task Decomposition and Parallel Multi-LLM Execution
  on Serverless (arXiv:2612.00386)'
source_url: https://arxiv.org/abs/2612.00386
date: 2026-12-03
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# Dependency-Aware Task Decomposition and Parallel Multi-LLM Execution on Serverless Workflows

## Overview

Complex LLM tasks are increasingly broken into dependent subtasks, but these subtasks are typically executed **sequentially by a single strong model**. That inflates latency (independent subtasks wait for unrelated ones to finish) and cost (simple subtasks are over-provisioned with an expensive model). RouteFlow is a serverless framework that decomposes a task into a **dependency graph**, assigns each subtask to a **strong, medium, or lightweight LLM** based on the type of computation it performs, and executes the graph as a serverless workflow in which independent subtasks run in parallel.

## Problem Statement

Two inefficiencies compound in sequential single-model execution of decomposed tasks:

1. **Latency** — independent subtasks are serialized behind each other even though they could run concurrently.
2. **Cost** — every subtask, including trivial ones, is served by the most expensive (strongest) model.

## Key Contribution

- A serverless framework that decomposes a task into a **dependency graph**.
- **Tiered model routing**: each subtask is assigned to a strong / medium / lightweight LLM according to the *type of computation* it requires, rather than one model for everything.
- **Serverless parallel execution** of independent subtasks as a workflow.

## Technical Approach

The pipeline has three stages: (1) decompose the task into subtasks and build their dependency graph; (2) classify each subtask by computation type and assign it to an appropriate LLM tier (strong/medium/lightweight); (3) execute the graph as a serverless workflow, launching independent subtasks in parallel so wall-clock time is governed by the critical path rather than the sum of all subtasks.

## Results

Evaluated on **100 LongCoT chemistry problems** (easy/medium/hard), using each problem's own decomposition, against two GPT-5.2 baselines (sequential and parallel):

| Configuration | End-to-end latency | Cost |
|---------------|--------------------|------|
| Parallel execution of independent subtasks | −22% vs sequential | — |
| + tiered routing (RouteFlow) | 1.47× speedup over sequential | −7–9% vs parallel baseline; −2–4% vs sequential |

Task success stays roughly constant: about **15–16 of 100 problems solved in every configuration**, so the latency/cost gains do not come at the price of accuracy.

## Relevance to Our Domain

Relevant to LLM serving, cloud infrastructure, and agent orchestration. The pattern — **dependency-graph decomposition + tiered model routing + serverless parallel execution** — is a concrete, deployable recipe for cutting latency and cost on complex multi-step LLM workloads while holding accuracy flat. It complements the KB's notes on model routing economics and agent-orchestration cost control, and the "critical path governs wall-clock" framing is a useful mental model for any DAG-based agent pipeline.

## References

- Paper: https://arxiv.org/abs/2612.00386 (cs.DC, cs.AI — Beem, Barrak; WoAIS '26 / Middleware 2026)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.00386
- Related: `explanation-multi-agent-orchestration-cost-control.md`, `howto-model-routing-economics-hybrid-local-cloud-llm.md`
