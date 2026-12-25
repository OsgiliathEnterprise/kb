---
title: Understanding and Preventing KV Capacity Driven Metastability in Agentic LLM
  Serving
diataxis: How-to Guide
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: Understanding and Preventing KV Capacity Driven Metastability in Agentic
  LLM Serving (arXiv:2612.41320)'
source_url: https://arxiv.org/abs/2612.41320
date: 2026-12-23
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- how-to
---
# RampMeter — Admission Control for Agentic KV Capacity

## Overview
Agentic serving workloads can enter a positive-feedback collapse: a burst admits more sessions, their KV prefixes exceed capacity, prefixes are evicted, recomputation increases load, and further sessions are admitted. RampMeter prevents this metastability by controlling admission from expected KV demand rather than GPU memory utilization alone.

## When to Use This
Use this procedure for long-horizon agents or other workloads whose open sessions hold large, growing KV footprints. It is relevant when prefix eviction and recomputation appear even while GPU memory utilization looks moderate.

## Procedure
1. **Estimate open-session KV demand.** Account for the demand created by sessions that are still active, especially long prefixes and sessions that continue to grow.
2. **Compare estimated demand with cache capacity.** Treat expected demand, not only current utilization, as the admission constraint.
3. **Gate new admissions.** Admit additional sessions only while expected KV demand remains below the safe capacity threshold.
4. **Watch the feedback signals.** Monitor prefix eviction, recomputation, session arrivals, and request latency to detect the start of the collapse loop.
5. **Tune from production traces.** Evaluate the policy on traces with realistic agent sessions; the abstract does not specify a universal estimator or threshold.

## Key Insight
RampMeter uses admission control to break the burst → KV-capacity pressure → eviction → recomputation feedback loop. GPU memory utilization by itself is too indirect a signal for this workload.

## Results
On two production agentic traces, RampMeter prevents the collapse and restores **almost 90% of calls within their SLOs**.

## Relevance to Our Domain
This is a concrete serving-policy pattern for agentic infrastructure. It complements KV-cache tiering and prefetch optimization by limiting the demand that those mechanisms must support.

## References
- Paper: https://arxiv.org/abs/2612.41320
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.41320
