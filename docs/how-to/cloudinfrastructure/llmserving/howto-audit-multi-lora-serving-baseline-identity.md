---
title: Which vLLM? Baseline Identity and Version Sensitivity in Multi-LoRA Serving
  Evaluations
diataxis: How-to Guide
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: Which vLLM? Baseline Identity and Version Sensitivity in Multi-LoRA
  Serving Evaluations (arXiv:2612.25800)'
source_url: https://arxiv.org/abs/2612.25800
date: 2026-12-17
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- how-to
---
# Which vLLM? — Baseline Identity Sensitivity in Multi-LoRA Serving Evaluations

## Overview
A "measurement audit" paper: when systems papers report speedups against "vLLM", the label hides several incompatible baselines. A companion study of 62 multi-LoRA serving papers (arXiv:2611.35270) found the label covers unlike configurations; this paper goes from reading to **running** — executing the shipped baselines of two widely cited systems, reading the code of a third, and quantifying how far baseline choice moves the reported result.

## Problem Statement
Serving many LoRA adapters on one base model is evaluated against "vLLM" without stating *which* vLLM configuration. If the baseline itself swings by several-fold depending on configuration and engine version, published comparative gains are uninterpretable.

## Key Findings (lookup material)
- **Three artifacts, three different stand-ins** for a vLLM multi-adapter baseline — all built on vLLM releases that could not serve adapters natively; each runs base-model computation only.
- **Version cliff**: one artifact's baseline launcher depends on how one vLLM function accounts for GPU memory — starts every published configuration up to vLLM 0.2.4; on 0.2.5 (released after the paper) it either fails or starts a worker returning empty responses that the client still counts as served.
- **Measurement asymmetry**: the client times the first response chunk (streaming) for the proposed system but a non-streaming endpoint for the baseline — baseline attainment ends up 5–10× lower than with streaming.
- **Configuration sensitivity** (fixed workload: Qwen3-8B, A100 80 GB, vLLM 0.34.0, 128 adapters):
  - goodput moves up to **1.4×** among 16–128 adapter slots;
  - **>7×** against the engine default of one slot;
  - **≈2.6–3.7×** between bare base model and native multi-adapter serving;
  - at two adapters, merged copies score 0.70–0.72× of native serving without the MPS daemon, 1.10–1.20× with it.

## How to Use This Note
When reading or writing a multi-LoRA serving paper, demand a stated baseline protocol: engine version, adapter-slot configuration, streaming vs non-streaming measurement, and whether the baseline does native multi-adapter serving or base-model-only. The authors release scripts, logs and a short re-runnable protocol: https://github.com/kliukovkin/multi-lora-bench

## Relevance to Our Domain
Directly applicable to how we evaluate LLM serving claims in the KB (see the ServeRoofline latency-prediction note in the same topic). It is also a cautionary tale for any benchmark harness we build: an asymmetric client (streaming for one system, non-streaming for the baseline) silently produced an order-of-magnitude baseline distortion in a published artifact.

## References
- Paper: https://arxiv.org/abs/2612.25800
- Companion survey: arXiv:2611.35270 (62-paper study of "vLLM" baseline labels)
- Related: explanation-reference-serve-roofline-tpot-latency-prediction
