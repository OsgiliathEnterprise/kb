---
title: 'SamePath: Full-Stack Deterministic LLM Inference Across GPU Generations and
  Vendors'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: arXiv
source_url: https://arxiv.org/abs/2612.11575
date: 2026-12-08
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# SamePath: Full-Stack Deterministic LLM Inference Across GPU Generations and Vendors

## Overview
SamePath (Wang et al., Duke/UISC group; 23 pp.) claims the **first serving system achieving bit-identical determinism for BF16 checkpoints across NVIDIA and AMD GPUs**. Determinism here means: same checkpoint, prompt, and seed → bit-identical tokens *and* log-probabilities across runs — the property that underpins stable on-policy RL, reproducible evaluation, and verifiable serving. Code promised at github.com/Afterglow231/SamePath.

## Problem Statement
Non-determinism contaminates **every layer** of the serving stack:
- **Runtime**: scheduling, speculative decoding, parallelism strategies;
- **Kernels/compilers**: reduction orders, fusion choices;
- **Hardware**: instruction sets and tensor cores.

Consequently, today's determinism guarantees shatter whenever runtime features, model families, GPU generations, or vendors change — e.g., you cannot move an RL rollout worker from Hopper to MI-series and keep log-probs comparable.

## Technical Approach
One invariant enforced at every layer: **each output value is computed by the same arithmetic operations in the same order**, regardless of how its request is batched, scheduled, or parallelized. The design comes in three tiers that *trust progressively fewer hardware operations*, and thus reach progressively farther:

| Tier | Trusts | Reaches |
|------|--------|---------|
| **Family** | more native HW ops | within a GPU family (e.g., Hopper + Blackwell) |
| **Cross** | fewer | four NVIDIA generations |
| **XV** | fewest | NVIDIA **and** AMD (cross-vendor) |

Lower trust in hardware = reimplementing more arithmetic in software = more overhead, but wider determinism domain.

## Results
- Evaluated on **eight GPU types and four models**.
- Throughput retained vs. default non-deterministic serving: **60–81% within a GPU family, up to 55% across vendors**.
- Beats SGLang's same-GPU deterministic mode by up to **2.6× (Family)** and **2.0× (XV)**.

## Relevance to Our Domain
- For anyone doing **RL post-training with self-hosted serving** (our RLHF/agent-training notes), cross-vendor bit-exactness removes a silent class of training instability: reference-model log-probs computed on different hardware than the actor.
- The tiered-trust architecture is a reusable design pattern: make the determinism/performance dial explicit by parameterizing *how much hardware arithmetic you're willing to trust*.
- Practical guidance today: expect to pay ~20–45% throughput for full-stack determinism; plan capacity accordingly rather than assuming free reproducibility.

## References
- Paper: https://arxiv.org/abs/2612.11575 (cs.DC, cs.OS)
- Code: https://github.com/Afterglow231/SamePath
- Related in vault: `explanation-tritify-deterministic-integer-inference.md` (determinism as compiler primitive), ml-reproducibility topic
