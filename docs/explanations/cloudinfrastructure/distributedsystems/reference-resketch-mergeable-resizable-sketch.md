---
title: 'ReSketch: A Mergeable, Partitionable, and Resizable Sketch'
diataxis: Explanation
domain: cloud-infrastructure
topic: distributed-systems
source: 'arXiv: ReSketch: A Mergeable, Partitionable, and Resizable Sketch (arXiv:2612.44582)'
source_url: https://arxiv.org/abs/2612.44582
date: 2026-12-28
keywords:
- knowledge-base
- distributed-systems
- cloud-infrastructure
- explanations
---
# ReSketch: A Mergeable, Partitionable, and Resizable Sketch

## Overview
ReSketch is a matrix-based frequency-estimation sketch designed for dynamic, data-intensive systems. It combines resizability, enhanced mergeability, and partitionability rather than treating those properties as separate design goals.

## Problem Statement
A conventional sketch fixes its dimensions—and therefore its accuracy—at construction. That limits adaptation to changing capacity and accuracy requirements, especially in distributed, parallel, or rolling-time-window systems where resources and operations must scale elastically.

## Key Contribution
- Formalizes resizability, enhanced mergeability, and partitionability.
- Supports merging sketches of different sizes with controllable accuracy.
- Allows accumulated state to be split across workers.
- Provides an analysis method for bounding runtime error across sequences of resize, merge, and partition operations.
- Evaluates accuracy and timeliness trade-offs against available baselines.

## Technical Approach
The design combines consistent hashing, per-bucket quantile sketching, and partition-aware hashing. Its matrix-based organization is intended to make the three properties orthogonal to other matrix-based sketch mechanisms. The paper's error analysis follows sequences of structural operations rather than considering only a static sketch.

## Results
The abstract reports an empirical study showing strong accuracy benefits while maintaining competitive and stable timeliness, but it does not provide numerical accuracy or latency values. The paper is an extended version of a SIGMOD 2027 submission.

## Relevance to Our Domain
ReSketch is relevant to distributed frequency estimation where sketches must be resized, merged, or partitioned during execution. It provides a concrete reference for reasoning about structural operations, error propagation, and elastic resource use in data-intensive systems.

## References
- Paper: https://arxiv.org/abs/2612.44582
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.44582

## Grounding
Checked on 2026-12-29 against the arXiv abstract page and API record. This is an original synthesis; no numerical results beyond the abstract were inferred. Citation-impact lookup was unavailable, and targeted related-work web searches returned no usable results.
