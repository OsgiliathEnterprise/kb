---
title: EvoServe — Recursive Self-Improvement for LLM Inference Serving Optimization
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: EvoServe: Evolving LLM Inference Serving Systems through Recursive Self-Improvement (arXiv:2612.27311)'
source_url: https://arxiv.org/abs/2612.27311
arxiv_id: '2612.27311'
date: 2026-12-20
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- recursive-self-improvement
- sglang
- explanations
visibility: public
---
# EvoServe: Evolving LLM Inference Serving Systems through Recursive Self-Improvement

## Overview

Tuning an LLM serving stack is a moving-target optimization problem: every deployed change shifts the bottleneck, and throughput, latency and generation quality trade against each other. EvoServe reframes serving optimization as a **human-guided recursive self-improvement (RSI)** loop in which a coding agent proposes, implements, and evaluates changes to the serving system, while a human sets stage goals and gates deployments.

## Problem Statement

Serving optimizations are interdependent: a configuration that doubles throughput may blow latency SLOs or degrade output quality, and yesterday's fix can become today's bottleneck. Manual tuning loses the *reasoning* behind past experiments — failures and their rationales evaporate, so search restarts from scratch and repeats mistakes.

## Key Contribution

- A closed loop: from the approved baseline, a coding agent uses **profiling results plus accumulated prior experience** to implement and evaluate candidate changes, with generation-quality checks when relevant.
- **Approved changes become the new baseline** for the next round (the recursive step); rejected ones are retained as evidence.
- A **persistent skill** stores experimental evidence and decision rationales, so the agent's search improves with history instead of resetting.
- Explicit human-in-the-loop roles: stage goals, search guidance, and review of deployment proposals.

## Technical Approach

EvoServe operates on deployed serving systems (evaluated on two SGLang deployments). Each round: profile → agent proposes change informed by the skill's memory of prior outcomes → implement → benchmark throughput/latency, quality-checking output when the change could affect generation → human review → baseline update. The paper pays attention to *negative* knowledge: how prior failures steer candidate design away from known traps.

## Results

- RTX PRO 5000 deployment: throughput **1.14 → 2.14 QPS** (~1.9×).
- H20 deployment: **28.81 → 34.34 QPS**, with mean TTFT also dropping **22.6%** at the lower load point.
- Analysis shows configuration changes can *reverse* previously attributed optimization gains, and documents how the agent uses recorded failures to shape later candidates.

## Relevance to Our Domain

This is RSI applied to **systems operations rather than model training** — a distinct pattern from the agent-training self-improvement notes in the KB. The transferable ideas for anyone operating serving infrastructure: (1) bottleneck reassessment must be continuous because fixes migrate the bottleneck; (2) an evidence-and-rationale "skill" file makes an optimization agent compound its learning; (3) human gates on deployment keep quality regressions out of the loop. The "gains reversing after later config changes" finding is a caution for anyone benchmarking serving stacks once and freezing conclusions.

## References

- Paper: https://arxiv.org/abs/2612.27311
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.27311?fields=title,citationCount,year
- Related: KB notes on SGLang/MoE serving in `explanations/cloudinfrastructure/llmserving/`; RSI notes in `explanations/aimachinelearning/agenttraining/`
