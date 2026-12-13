---
title: Optimizing LLM Inference on Heterogeneous Edge SoCs with Operator-Level Controls
diataxis: Explanation
domain: cloud-infrastructure
topic: edge-compute
source: 'arXiv: Optimizing LLM Inference on Heterogeneous Edge SoCs with Operator-Level
  Controls (arXiv:2612.05714)'
source_url: https://arxiv.org/abs/2612.05714
date: 2026-12-03
keywords:
- knowledge-base
- edge-compute
- cloud-infrastructure
- explanations
---
# Optimizing LLM Inference on Heterogeneous Edge SoCs with Operator-Level Controls

## Overview
On-device LLM inference on heterogeneous edge SoCs trades off privacy, latency, and energy — but exploiting the CPU+NPU pair efficiently is hard because matrix-multiplication (MM) performance varies substantially across tensor geometries and accelerator configurations, and the NPU may have limited accelerator-addressable memory. This paper presents a two-stage **shape-aware MM placement** framework, implemented as a ~3,000-LOC Rockchip NPU backend for llama.cpp.

## Technical Specification
**Stage 1 — profiling.** Profile each *unique* MM geometry (not every call) across CPU and NPU configurations to learn where each shape actually wins.

**Stage 2 — budgeted placement.** Select which MM instances run on the NPU under its memory budget, explicitly accounting for activation buffers that are **shared by equal-geometry MMs** (deduplicating buffer cost rather than charging it per occurrence).

**Backend capabilities.** Fine-grained per-operator placement decisions, multi-core NPU execution, and efficient memory/layout management — i.e., operator-level controls on top of llama.cpp's runtime.

## Results
Evaluated across **18 model-quantization pairs**:

| Strategy | Avg prefill throughput gain | Avg decode throughput gain |
|---|---|---|
| vs shape-unaware FCFS baseline | +32.9% | +20.2% |
| vs CPU-only | +253.8% | +12.6% |

Shape-aware placement outperformed both baselines **in every one of the 18 pairs** — the gains are not driven by a few favorable models.

## Relevance to Our Domain
Concrete, reusable knobs for on-device LLM serving: (1) treat MM geometry as a first-class scheduling dimension, not an implementation detail; (2) account for shared activation buffers when budgeting NPU memory; (3) FCFS operator dispatch is a measurable anti-pattern (+32.9% prefill left on the table). Pairs with the Spade edge-fleet placement and SmartIntent serverless-edge notes in this topic — those address *where* to run models, this one addresses *which operators* run where inside a single SoC.

## Why per-geometry profiling beats heuristic dispatch
Traditional heterogeneous runtimes assign operators by type or availability; this work shows the decision is *shape-dependent* — the same matmul operator can be an NPU win at one geometry and a loss at another (due to tiling efficiency and the cost of staging tensors into the NPU's limited accelerator-addressable memory). Profiling *unique geometries* rather than every call keeps the profiling pass tractable, and the budgeted placement step is what turns the profile data into a placement that fits the NPU memory budget — charging activation-buffer cost once per equal-geometry group rather than per instance is the key modeling refinement over naive per-op accounting.

## Publication Details
- Accepted at DATE 2027 (Design, Automation and Test in Europe).
- Categories: cs.AR (primary), cs.SE. DOI: https://doi.org/10.48550/arXiv.2612.05714

## References
- Paper: https://arxiv.org/abs/2612.05714
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.05714
- Authors: Hanzhang Ma, Qianjun Zheng, Bohua Zou, Debayan Roy, Sudeep Kanav, Binqi Sun, Lin Wang, Yutao Liu
