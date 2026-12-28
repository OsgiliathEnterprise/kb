---
title: A Queue-Theoretic Framework for High-Throughput Computed Tomography
diataxis: How-to Guide
domain: cloud-infrastructure
topic: distributed-systems
source: 'arXiv: A Queue-Theoretic Framework for High-Throughput Computed Tomography
  (arXiv:2612.40873)'
source_url: https://arxiv.org/abs/2612.40873
date: 2026-12-27
keywords:
- knowledge-base
- distributed-systems
- cloud-infrastructure
- how-to
---
# A Queue-Theoretic Framework for High-Throughput Computed Tomography

## Overview
QRECON treats filtered back-projection as a queueing and scheduling problem rather than as a fixed GPU pipeline. It dynamically balances filtering between CPU and GPU, overlaps computation with data movement, and combines that scheduler with specialized GPU kernels for CT reconstruction.

## Problem Statement
Three-dimensional CT reconstruction using filtered back-projection is compute-intensive. On heterogeneous systems, a static placement of filtering and back-projection can overload the GPU while other resources remain underused. Simply adding more GPUs does not remove the need to coordinate computation and data movement.

## Key Contribution
- A **binary-controlled queueing model** of the FBP workflow and a queue-aware online scheduling strategy.
- Dynamic offloading of filtering from GPU to CPU to relieve GPU pressure.
- Full overlap of CPU/GPU computation and data movement.
- A GPU kernel design combining **cuFFTDx-based filtering-kernel fusion** with mixed-precision Tensor Core Unit acceleration of back-projection.

## Procedure / Implementation Path
1. Represent the FBP stages as a binary-controlled queueing system.
2. Use the resulting online scheduler to decide when filtering should run on GPU or CPU.
3. Schedule CPU/GPU computation and data transfers to overlap rather than form sequential pipeline stages.
4. Integrate cuFFTDx filtering fusion and mixed-precision TCU back-projection for the GPU side of the pipeline.
5. Measure single-GPU and multi-GPU throughput against state-of-the-art FBP implementations.

## Results
- **1.82×** speedup on a single A100 and **1.84×** on a single H100 relative to the compared state-of-the-art implementations.
- **1.2–2.3×** speedup on multi-GPU systems.
- The authors report that this enables near-real-time reconstruction at high resolution; these figures are specific to the evaluated FBP pipelines and hardware.

## Relevance to Our Domain
QRECON is a concrete example of heterogeneity-aware scheduling: the scheduling policy and the kernels are designed together. The reusable principle is to model the pipeline as a queue, place stages according to current resource pressure, and preserve overlap instead of optimizing each accelerator in isolation.

## References
- Paper: https://arxiv.org/abs/2612.40873
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.40873 (citationCount=0 at check time)
