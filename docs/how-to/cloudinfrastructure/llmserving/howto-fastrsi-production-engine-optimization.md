---
title: 'FastRSI Technical Report: Fast, Non-Intrusive Recursive Self-Improvement on
  Production Inference Engines'
diataxis: How-to Guide
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: FastRSI Technical Report: Fast, Non-Intrusive Recursive Self-Improvement
  on Production Inference Engines (2612.45300)'
source_url: https://arxiv.org/abs/2612.45300
date: '2026-12-29'
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- how-to
---
# FastRSI: Fast, Non-Intrusive Recursive Self-Improvement

## Overview

FastRSI is a removable closed-loop system for optimizing unmodified production inference engines. It combines runtime generation replacement, fast fallback replacement, a virtual-clock performance model and fresh-process certification. The aim is to search scheduler, memory-pool and GPU-kernel changes without forking the engine or paying for every trial with a cold restart.

## Problem Statement

Testing a local edit to a scheduler, memory pool or captured GPU graph can require minutes of worker restarts and CUDA-graph recapture. Live patching risks stale graph replay, while replacing the whole engine can break upstream compatibility. Serial host-side searches also leave GPUs underused.

## Key Contribution

- Uses a five-method adapter so the optimization system can be removed without forking the engine.
- Replaces an engine generation through native constructors over resident workers, communicators and weights.
- Provides worker-group replacement with pre-CUDA staging and weight-vault reuse for incompatible edits.
- Replays the unmodified Python scheduler on a virtual clock to rank candidates without throughput vetoes.
- Certifies promoted artifacts in fresh upstream processes with no FastRSI dependency.

## Technical Approach and Procedure

1. Attach FastRSI through its adapter while keeping the production engine unmodified.
2. For a candidate edit, rebuild the affected generation using resident workers, communicators and weights; use worker-group replacement when the edit is incompatible.
3. Replay the engine's own scheduler on a virtual clock, apply FX capacity checks and rank candidates.
4. Promote only artifacts that pass certification in fresh upstream processes.
5. Measure trial rate and certified online throughput against cold-restart search.

The abstract reports generation rebuilds of 4.4–8.8 seconds on SGLang stress suites and 13.6–30.2 seconds on a 511 GB MoE model.

## Results

- FastRSI reaches 2.26× the trial rate of serial cold restarts in an eight-candidate replay.
- It raises certified online throughput by 11.7%–42.9% over cold-restart search across five standard-checkpoint ablations.
- In a four-hour, 511 GB MoE run, the reported gains are +6.6% online and +47.7% observations per hour.
- Promoted artifacts deliver 1.59–3.89× online LLM speedups, with a reported maximum of 5.30× at batch size 128.

## Relevance to Our Domain

This procedure is directly relevant to LLM-serving operations: it separates fast candidate search from final certification and avoids making experimental optimization a permanent fork of the serving engine.

## References

- Paper: https://arxiv.org/abs/2612.45300
- DOI: https://doi.org/10.48550/arXiv.2612.45300
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.45300

## Grounding

Checked on 2026-12-29 against the arXiv abstract page and API record. This is an original synthesis based on the abstract; no full-text reproduction or independent result verification was attempted. Semantic Scholar citation lookup and targeted related-work searches were unavailable.
