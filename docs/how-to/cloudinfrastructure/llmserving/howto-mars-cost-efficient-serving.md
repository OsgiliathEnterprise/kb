---
title: MARS — Surrogate-Guided Measured Search for Cost-Efficient LLM Serving
diataxis: How-to Guide
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: Surrogate-Guided Measured Search for Cost-Efficient LLM Serving Configurations
  (arXiv:2612.40066)'
source_url: https://arxiv.org/abs/2612.40066
date: '2026-12-25'
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- how-to
---
# MARS — Surrogate-Guided Measured Search for Cost-Efficient LLM Serving

**Authors:** Vishwanath Kumaraswamy, Rohit Saboo, Fatemeh Mansoori, and collaborators  
**Subjects:** cs.DC, cs.AI, cs.LG

## Overview

MARS (Model Acceleration and Recommendation Service) searches jointly over the main choices that determine LLM serving cost: cloud instance, serving framework, numerical precision, tensor-parallel degree, and engine settings. It combines a roofline model built from hardware specifications with repeated measurements on the target hardware.

## Problem Statement

The configuration space is large and the choices interact. The paper reports roughly **12,480–66,200** feasible candidates per model and precision setting after infeasible combinations are removed, while a single-GPU benchmark can cost about half a GPU-hour. Offline prediction alone is insufficient, and tuning only the engine on a fixed stack misses larger savings from instance, framework, precision, and parallelism choices.

## Key Contribution

- Searches the full stack rather than only engine parameters.
- Ranks candidates with a roofline surrogate derived from published hardware specifications.
- Benchmarks a small batch on the target hardware in each round and corrects the surrogate from those measurements.
- Evaluates the resulting recommendations on production workloads.

## Technical Approach

1. Enumerate feasible configurations across instance, framework, precision, tensor parallelism, and engine settings.
2. Use the roofline model to rank every candidate without running a full benchmark for each one.
3. Measure a small batch on the actual target hardware.
4. Update the surrogate using the measured results and continue the search within the measurement budget.
5. Validate the recommended configuration against the workload requirements.

## Results

- Across five LLMs, with up to four NVIDIA GPU families and two serving frameworks per model, MARS measured **fewer than 0.3%** of candidates.
- It found configurations within about **3%** of the cheapest configuration measured by any method.
- Against a written tuning protocol executed by an agent, MARS tied the protocol in five of ten settings and cost **7–55% less** in the other five; four of those gains came from a different instance or tensor-parallel degree.
- On eight production workloads at Amazon, recommendations reduced serving cost by a **median of 20%**.

## Relevance to Our Domain

MARS is a concrete procedure for cost-aware LLM serving. It is especially useful when the largest savings come from changing the instance or tensor-parallel degree rather than from fine-tuning engine flags. The abstract announces code at https://github.com/amzn/MARS for 2027-02-20; it should not be treated as available before that date.

## References

- Paper: https://arxiv.org/abs/2612.40066
- PDF: https://arxiv.org/pdf/2612.40066
- Code announced by the authors: https://github.com/amzn/MARS
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.40066
