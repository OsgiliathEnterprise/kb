---
title: 'OverDrive: Fast and Fresh Serving of Vision-Language Driving Programs on Camera
  Streams'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: OverDrive: Fast and Fresh Serving of Vision-Language Driving Programs
  on Camera (arXiv:2612.13518)'
source_url: https://arxiv.org/abs/2612.13518
date: 2026-12-10
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# OverDrive: Fast and Fresh Serving of Vision-Language Driving Programs on Camera Streams

## Overview

VLMs are becoming the reasoning core of autonomous driving — e.g., trajectory-planning programs — but serving them **on the vehicle, in real time, on a continuous camera stream** breaks the assumptions of conventional model serving. OverDrive is a serving system for heterogeneous VLM driving programs built around a reframing: what matters to the vehicle is not per-request latency in the abstract but whether the vehicle **holds a fresh-enough trajectory** when the next action is taken. Combining an offline per-program optimiser (faithful reimplementation search) with an online scheduler, OverDrive achieves **1.5–1.9× single-frame speedups** on four driving programs and raises the fresh-trajectory time fraction from **at most 3% to 49–63%**.

## Problem Statement

Three properties of on-vehicle VLM serving defeat standard techniques:

1. **Continuous stream, strict latency**: each camera frame can affect the vehicle's immediate action, so frame-dropping and batching strategies — the bread and butter of batch-oriented serving — are inadequate.
2. **Program heterogeneity**: prior work optimises specific VLM models, but hand-written optimisations for one driving program do not transfer to others.
3. **Optimisation search is hard**: VLM inference latency depends on many interacting techniques and configurations; good choices require careful analysis and search, not manual tuning.

## Technical Approach

- **Common program language**: each driving program is described in a unified representation, from which OverDrive *derives which work every frame must do* — the irreducible per-frame computation.
- **Offline phase**: using that structure, OverDrive searches for a faster implementation that **stays faithful to the original** program's behaviour.
- **Online phase**: it produces a schedule that keeps **the vehicle's trajectory fresh** — allocating compute so the driving decision pipeline always has a usable, recent trajectory rather than uniformly fast-but-stale responses.

## Results

- Single-frame speedups of **1.5–1.9×** on four driving programs.
- **1.20×** over expert optimisation on another program.
- An optimised program **1.41× faster than a standard autotuner** finds.
- Fraction of time the vehicle holds a fresh-enough trajectory: **≤3% → 49–63%** — the safety-relevant metric, not raw throughput.

## Relevance to Our Domain

The "freshness as the serving objective, not per-request latency" framing generalises to any agentic serving system where outputs feed a control loop (robotics, autoscalers, continuous monitoring agents): schedule *value of information* rather than requests, and let an offline reimplementation search plus online prioritisation decouple cost from nominal latency. It is the agentic-workload counterpart to the KV-cache and batch-makespan serving notes already in this topic.

## References

- Paper: https://arxiv.org/abs/2612.13518
- Related notes: `explanation-batch-makespan-llm-agent-workloads.md`, `explanation-aggron-agentic-kv-cache-compression.md` (this topic)
