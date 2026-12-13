---
title: 'Mind the Gap: Minimizing Bubbles in Pipeline-Parallel LLM Serving'
diataxis: How-to Guide
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: Mind the Gap: Minimizing Bubbles in Pipeline-Parallel LLM Serving
  (arXiv:2611.36722)'
source_url: https://arxiv.org/abs/2611.36722
date: 2026-12-01
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- how-to
---
# Mind the Gap: Minimizing Bubbles in Pipeline-Parallel LLM Serving

## Overview

A systems paper on making **pipeline parallelism (PP)** actually pay off for LLM serving. When a model outgrows one tightly-coupled accelerator group (PCIe or NVLink domain), PP is the standard escape hatch — but pipeline bubbles prevent PP from converting its communication advantage into throughput. The paper identifies four bubble types, shows that the configuration levers serving engines already expose all interact with each other, and presents **Headway**, a co-optimizer that jointly tunes them: +17.5% average token throughput (up to +32.6%) over state-of-the-art PP serving in co-located mode, +19.2% in disaggregated mode.

## Problem Statement

Pipeline bubbles — idle time on a stage while waiting for work from neighbors — come in four distinct flavors: across stages, across microbatches, memory-related, and at the prefill/decode (P/D) handoff. Each serving-engine knob (layer partitioning, prefill chunk size, speculative draft length, request admission, prefill microbatching) moves *more than one* bubble type simultaneously, so tuning any single knob in isolation leaves throughput unclaimed.

## Key Contribution

- **Bubble taxonomy**: four bubble types across stages, microbatches, memory, and the P/D handoff — with an analysis of which configuration lever affects which bubbles.
- **Interaction insight**: levers are coupled; isolated tuning is provably suboptimal.
- **Headway co-optimizer**:
  - selects the **layer partition offline** (repartitioning at runtime is computationally costly),
  - jointly schedules **prefill chunk size and speculative draft length online** under TTFT and TPOT guards,
  - coordinates **request admission and prefill microbatching** in P/D-disaggregated serving.

## Technical Approach (tuning procedure)

1. **Offline**: choose the layer partition across pipeline stages — expensive to change at runtime, so fix it first using workload characteristics.
2. **Online per-step**: schedule prefill chunk size and speculative draft length together, subject to time-to-first-token (TTFT) and time-per-output-token (TPOT) SLO guards.
3. **P/D disaggregated deployments**: additionally coordinate request admission with prefill microbatching so decode stages aren't starved by uneven prefill bursts.

The evaluation replays real coding-agent sessions across two models, comparing against state-of-the-art pipeline-parallel serving systems in both co-located and disaggregated topologies.

## Results

- Co-located: **+17.5% average token throughput** (up to +32.6%) over SOTA PP serving.
- Disaggregated: **+19.2%** throughput improvement.
- **−17.6% mean time between output tokens** at comparable TTFT latency — the gains come from fewer idle stages, not from breaking SLOs.

## Relevance to Our Domain

- Directly applicable to any deployment where a model doesn't fit one NVLink/PCIe domain — an increasingly common situation as context lengths and model sizes grow (pairs with our parallelism-strategy and GPU-cluster notes).
- The "levers interact, co-optimize" framing generalizes beyond PP: it's the same lesson as KV-cache/prefill/decode disaggregation tuning in our llm-serving topic.
- Coding-agent session workloads are the evaluation target — relevant to agent-infrastructure cost planning (cf. batch makespan and energy-latency trade-off notes).

## References

- Paper: https://arxiv.org/abs/2611.36722
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.36722
