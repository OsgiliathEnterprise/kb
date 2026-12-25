---
title: 'A Survey of Large Language Model Quantization: Representation, Optimization,
  System, Evaluation, Application and Frontier'
diataxis: Explanation
domain: cloud-infrastructure
topic: gpu-compute
source: 'arXiv: A Survey of Large Language Model Quantization: Representation, Optimization,
  (arXiv:2612.04985)'
source_url: https://arxiv.org/abs/2612.04985
date: 2026-12-25
keywords:
- knowledge-base
- gpu-compute
- cloud-infrastructure
- explanations
---
# A Survey of Large Language Model Quantization: Representation, Optimization, System, Evaluation, Application and Frontier

## Overview
This is a design-oriented survey of LLM quantization that reframes the field around a single, unified framework instead of a flat list of methods. It characterizes the entire quantization design space through three complementary lenses — **representation**, **optimization**, and **system** — and then uses that shared lens to review evaluation metrics and benchmarks, practical applications, and open challenges. The companion repository (github.com/DUT-General-AI-Lab/Awesome-LLM-Quantization) tracks the methods it covers. Its value is as a *map*: once you can place any quantization technique in these three perspectives, comparing design choices and predicting their quality/efficiency trade-offs becomes systematic rather than ad hoc.

## Problem Statement
As LLMs grow larger and take on more reasoning and agentic capability, the compute cost of inference makes efficient deployment increasingly hard. Quantization — representing weights and activations at lower numerical precision — is the main lever for cutting that cost, but it can degrade model quality. The practical problem is therefore a balancing one: choose a quantization design that preserves enough accuracy *for your target hardware and workload*, not just the globally best-accuracy or best-compression scheme. Most prior work presents individual techniques in isolation, making it hard to see how they relate or why one beats another on a given deployment.

## Key Contribution
- A **unified, design-oriented framework** with three complementary perspectives:
  - **Representation** — *what* is quantized and *how* tensors are transformed, partitioned, and encoded into low-bit formats (e.g., per-tensor vs. group-wise scales, symmetric vs. asymmetric encodings, which tensors/parameters get lower precision).
  - **Optimization** — *how* the quantization design is selected or learned: calibration data, optimization objectives, which variables are adjustable, and the solution strategy (search, gradient-based, etc.).
  - **System** — *how* the low-bit representation actually achieves execution efficiency in practice: deployment integration, operator fusion/optimization, kernel implementation, and hardware support.
- A **"common design law"** for comparing methods: describing every technique across all three perspectives gives a consistent basis for assessing the implications of each choice on both model quality and deployment efficiency.
- A review layer covering **evaluation metrics/benchmarks**, **practical applications**, and a discussion of **challenges and future directions** — intended as both a reference for existing methods and a foundation for joint algorithm+system design of low-bit LLMs.

## Technical Approach
Rather than organizing by model size or by year, the survey organizes by *design decision*. Each quantization method is described along the same three axes (what/representation, how-learned/optimization, how-run/system). This makes cross-method comparison direct: two methods that differ only in their optimization strategy but share a representation and system path can be isolated and contrasted. The framework explicitly treats quantization as a co-design problem — the algorithmic choice (representation + optimization) only delivers efficiency once the system perspective (kernels, operators, hardware) is satisfied.

## Results
As a survey, the paper contributes no new benchmarks; its contribution is the organizing framework and the curated coverage. The practical payoff is a reusable taxonomy for (a) locating any specific quantization technique within the design space, and (b) reasoning about which perspective is the likely bottleneck when a low-bit deployment underperforms on a given target.

## Relevance to Our Domain
Directly supports the KB's **GPU compute / efficient inference** coverage, where concrete low-bit work already lives (e.g., sub-3-bit quantization references, fast 4-bit KV-cache decoding on Hopper, FP4 MLA decoding). This survey provides the *conceptual scaffold* to connect those individual techniques: it tells you whether a given method's advantage comes from its representation choice, its calibration/optimization strategy, or its system/kernel integration — and which of those must move next. Useful as a reference note that other quantization entries can link back to for context.

## References
- Paper: https://arxiv.org/abs/2612.04985 (v1, submitted 2026-12-03; primary stat.ML)
- Authors: Haotian Gao, Feng Zhang, Changya Li, Guanghua Yu, Yutong Tian, Xiaotong Zhang, et al.
- Repository: https://github.com/DUT-General-AI-Lab/Awesome-LLM-Quantization
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.04985

## Status (verified 2026-12-05)
Title and abstract verified against the arXiv API metadata fetched 2026-12-05. Content derived from the published abstract; no new empirical claims introduced beyond what the survey states.
