---
title: Padding-Aware Adaptive Speculative Decoding for Efficient Deterministic LLM
  Serving
diataxis: How-to Guide
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: Padding-Aware Adaptive Speculative Decoding for Efficient Deterministic
  LLM Serving (arXiv:2612.31105)'
source_url: https://arxiv.org/abs/2612.31105
date: 2026-12-22
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- how-to
---
# Padding-Aware Adaptive Speculative Decoding for Efficient Deterministic LLM Serving

**Authors:** Jaeyeong Park , Changjo Lee , Myeonggyun Han

## Overview

Fixed-shape execution can make LLM serving reproducible by keeping target-model execution conditions consistent across varying batches. When the active batch is smaller than the fixed execution capacity, however, reserved token positions are wasted as padding. This paper reuses those positions for **speculative verification without changing the target execution shape**, while jointly selecting drafting depth and per-request verification lengths.

## Problem Statement

- Fixed-shape serving reserves capacity that may remain unused when the active batch is small.
- Padding can waste computation even when reproducible execution is desirable.
- A single drafting policy may not balance expected token progress against speculation overhead across requests and decoding rounds.

## Key Contribution

- Reuse of otherwise padded fixed-shape positions for **speculative verification**.
- Prediction of candidate acceptance and decoding-round cost to jointly select **batch-wide drafting depth** and **per-request verification lengths**.
- Fixed-shape verification and position-consistent token selection.
- Committed-prefix state management for reproducible execution across decoding rounds.

## Technical Approach

1. Keep the target model's execution shape fixed.
2. Identify reserved token positions that would otherwise be padding.
3. Predict candidate acceptance and decoding-round cost.
4. Use those predictions to select batch-wide drafting depth and per-request verification lengths.
5. Apply fixed-shape verification, position-consistent token selection and committed-prefix state management.
6. Test both efficiency and reproducibility across varying batching and speculation conditions.

## Results

- On an **NVIDIA H200 with Qwen3-32B**, mean end-to-end latency decreased by **37.9–59.6%** relative to CoRun across **1–5 QPS**.
- At **3–5 QPS**, it also achieved lower end-to-end latency than non-deterministic speculative decoding with a fixed speculation depth.
- Mean time per output token decreased by **25.0–47.2%** over the same comparison.
- In a representative workload, forward-execution decode efficiency improved by **1.53×**.
- Across the tested varying batching and speculation conditions, the system produced **identical output token sequences and selected-token log probabilities**.

## Relevance to Our Domain

This note complements the KB's speculative-decoding coverage by focusing on fixed-shape serving and reproducibility. The important pattern is to recover value from padded capacity without changing target execution conditions, and to evaluate identical outputs alongside latency improvements.

## References

- Paper: https://arxiv.org/abs/2612.31105
- Full text: https://arxiv.org/html/2612.31105v1
- PDF: https://arxiv.org/pdf/2612.31105
- DOI: https://doi.org/10.48550/arXiv.2612.31105 — subjects cs.DC, cs.CL and cs.LG.
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.31105
