---
title: 'Time-Asymmetry: Provably Near-Optimal LLM Scheduling'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: Time-Asymmetry: Provably Near-Optimal LLM Scheduling (arXiv:2612.35423)'
source_url: https://arxiv.org/abs/2612.35423
date: '2026-12-23'
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# Optimal LLM Scheduling: What Is Impossible vs. What Is Achievable

**Author:** Jerry Bao

## Overview

This theory paper separates two scheduling questions that are often conflated: whether a scheduler that does not know future output lengths can approach optimal latency, and whether a clairvoyant scheduler can do so in polynomial time. It proves an impossibility result for the first question and introduces Time-Asymmetry, a clairvoyant polynomial-time scheduler reported to approach optimal mean end-to-end request latency on nontrivial workloads.

## Problem Statement

LLM serving schedulers must decide how to order or batch requests to reduce mean end-to-end latency. Exact optimization is strongly NP-hard. Existing strongest guarantees are associated with clairvoyant schedulers, which know output lengths in advance; even Smallest Volume First (SVF) has only an approximately 3× latency bound relative to the optimal scheduler, which the paper characterizes as relatively loose.

## Key Contribution

- Proves that no non-clairvoyant scheduler can approach the optimal latency scheduler's performance in the setting studied.
- Introduces Time-Asymmetry, described as the first LLM scheduling algorithm with a provable approach to optimal performance on nontrivial request workloads.
- Provides a polynomial-time construction despite the strong NP-hardness of exact optimization.
- Shows in simulation that Time-Asymmetry can outperform contemporary schedulers without gaining an informational advantage over them.

## Technical Approach

Time-Asymmetry is clairvoyant: it uses knowledge of request output lengths. Its central theoretical result is a performance guarantee relative to the optimal scheduler, rather than only a heuristic latency improvement. The simulation comparison is especially useful because the baseline schedulers were also clairvoyant; any observed advantage therefore cannot be attributed solely to Time-Asymmetry having more advance information.

## Results

The abstract reports that Time-Asymmetry outperformed contemporary LLM scheduling algorithms with strong proven latency guarantees in simulation. It also establishes the boundary between achievable and impossible guarantees: non-clairvoyant scheduling cannot match the optimal approach, while polynomial-time clairvoyant scheduling can, in the nontrivial workload setting considered.

## Relevance to Our Domain

This is a theoretical reference for LLM-serving scheduling, not a deployment-ready scheduler by itself. It clarifies why output-length knowledge matters and why heuristic policies should be evaluated against both empirical latency and formal guarantees. It complements the KB's notes on KV scheduling, preemption, and serving policy design.

## References

- Paper: https://arxiv.org/abs/2612.35423
- HTML: https://arxiv.org/html/2612.35423v1
- PDF: https://arxiv.org/pdf/2612.35423
- DOI: https://doi.org/10.48550/arXiv.2612.35423
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.35423
