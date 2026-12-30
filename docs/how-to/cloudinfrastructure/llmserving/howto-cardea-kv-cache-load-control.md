---
title: 'Thrashing in the KV Cache: Load Control for Multi-Agent LLM Serving'
diataxis: How-to Guide
domain: cloud-infrastructure
topic: llm-serving
source: arXiv (2612.45137)
source_url: https://arxiv.org/abs/2612.45137
date: '2026-12-29'
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- how-to
---
# Thrashing in the KV Cache: Load Control for Multi-Agent LLM Serving

## Overview

The paper examines multi-agent tasks in which a planner call, several worker calls, and a final combining call are served by vLLM. Under KV-cache pressure, the engine preempts running calls and later recomputes their caches. The authors argue that the location of a waiting task matters: a task in flight holds KV memory and may need more for its final call, whereas a task waiting at the client holds none. They compare four control knobs on unmodified vLLM and introduce Cardea, which caps the number of tasks in flight according to cache capacity and each task's KV footprint.

## Problem Statement

Per-call priority alone does not reduce the memory required by tasks already in flight, while a simple admission limit does not account for the different KV footprints of planner, worker, and final calls. Because a final call must wait for all workers, poor admission decisions can create avoidable preemption and delay the task's last step.

## Key Contribution

- Distinguishes tasks in flight from tasks waiting at the client in terms of KV-memory ownership.
- Compares priority and admission remedies on unmodified vLLM.
- Introduces Cardea, a cache-size and per-task-footprint-based in-flight task cap.
- Evaluates bursty arrivals with a 2 GiB KV cache across eight workload seeds.

## Technical Approach and Procedure

1. Estimate the KV footprint required by each multi-agent task.
2. Compare the total in-flight footprint with the available KV cache budget.
3. Use Cardea to limit the number of tasks admitted in flight rather than relying only on call priority.
4. Let tasks wait at the client when the cache budget is exhausted.
5. Compare Cardea with first-come, first-served scheduling using latency-target and preemption metrics.

The abstract says Cardea and its load generator will be released; this note does not treat that promised code as inspected or verified.

## Results

With 2 GiB of KV cache, Cardea increased the share of tasks meeting all latency targets by an average of 20.5 percentage points across eight workload seeds. It reduced vLLM preemptions by 97%, and a task in flight spent up to 39% less time inside the engine.

## Relevance to Our Domain

This is a concrete admission-control pattern for agentic LLM serving. It highlights why task-level KV accounting can be more useful than per-call priority alone, especially when a final call depends on several workers.

## References

- Paper: https://arxiv.org/abs/2612.45137
- DOI: https://doi.org/10.48550/arXiv.2612.45137
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.45137

## Grounding

Checked on 2026-12-29 against the arXiv abstract page and API record. This is an original synthesis based on the abstract; no full-text reproduction or independent result verification was attempted. Semantic Scholar returned HTTP 429, and targeted web_search and SearXNG queries returned no usable related-work results.
