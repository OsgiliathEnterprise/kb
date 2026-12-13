---
title: 'Reflex: Serving Interactive World Models in Real Time'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: Reflex: Serving Interactive World Models in Real Time (arXiv:2612.05223)'
source_url: https://arxiv.org/abs/2612.05223
date: 2026-12-06
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# Reflex: Serving Interactive World Models in Real Time

## Overview
Diffusion-based world models are emerging as interactive simulators for robotics, gaming, and embodied AI, but serving them in real time is far harder than serving autoregressive LLMs: every interactive frame is a compute-heavy denoising pass with a strict user-facing deadline, GPU demand scales with *session length* rather than token count, and sessions arrive as unpredictable bursts. Reflex is a serving system that co-designs the inference pipeline and the request scheduler to meet strict frame-level interactivity for multi-session interactive world models.

## Problem Statement
Existing schedulers treat world-model serving like LLM serving, which is a fundamental mismatch. The critical resource is the frame deadline, not aggregate throughput, and long-running sessions create sustained contention that batch-oriented schedulers handle poorly — degrading the frame-rate stability that the interactivity of the simulator depends on.

## Key Contribution
- **Two-layer scheduling architecture**: a global admission controller caps concurrent sessions to preserve frame-rate stability, while a locality-aware GPU allocator co-places sessions that share cached visual context on the same GPUs and reuses that cache across scheduling decisions.
- **Pipeline-parallel denoising with adaptive per-frame step allocation**: the denoising chain is split across a cluster, and each frame dynamically receives more or fewer denoising steps depending on whether the frame-level deadline can be met — trading fidelity for latency only when necessary.
- **Real-time adaptive session management**: dynamic load balancing and checkpoint save/restore absorb bursty session arrivals while holding frame-level SLOs.

## Technical Approach
Reflex separates concerns across timescales: admission control (which sessions may run at all), placement (which GPU hosts which session, biased toward cached-context locality), and per-frame compute budgeting (how many denoising steps this frame gets). Because each frame has its own deadline, the scheduler can shed denoising steps mid-chain rather than dropping frames, which keeps the interactive loop alive under load. Checkpoint/restore lets long idle sessions release GPUs without losing accumulated context.

## Results
On production workloads spanning up to 1,000 concurrent sessions, Reflex achieves up to 23× lower p99 frame latency and 3.8× higher session throughput than state-of-the-art baselines, while enforcing strict per-frame SLOs.

## Relevance to Our Domain
This is a concrete case study in *non-LLM* generative serving: the same serving-infrastructure playbook (admission control, placement, cache locality, SLO-driven scheduling) applies to diffusion world models, but the scheduling unit shifts from tokens to frames and the concurrency driver shifts from prompt length to session duration. Useful contrast for the LLM-serving topic's scheduler and KV-cache notes.

## References
- Paper: https://arxiv.org/abs/2612.05223
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.05223
