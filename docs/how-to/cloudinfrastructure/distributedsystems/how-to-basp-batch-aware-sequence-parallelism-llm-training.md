---
title: 'BASP: Batch-Aware Sequence Parallelism for Communication-Efficient LLM Training'
diataxis: How-to Guide
domain: cloud-infrastructure
topic: distributed-systems
source: arXiv
source_url: https://arxiv.org/abs/2609.03151
date: 2026-09-02
keywords:
- knowledge-base
- distributed-systems
- cloud-infrastructure
- how-to
---
# BASP: Batch-Aware Sequence Parallelism for Communication-Efficient LLM Training

## Overview

Sequence parallelism is now standard for long-context LLM training, but existing methods are **batch-agnostic**: they apply uniform sequence partitioning across all batch sizes, which makes the all-to-all communication group unnecessarily large. BASP (Batch-Aware Sequence Parallelism) exploits batch structure by partitioning GPUs into *disjoint* sequence-parallel groups according to micro-batch size — shrinking each all-to-all group so communication is localized. On an NVIDIA A100 cluster it improves end-to-end training time by **1.17–1.31×** on Llama and Qwen models versus standard sequence-parallel baselines, with identical model accuracy and memory usage. Accepted at IEEE HPEC 2026.

## Problem Statement

- Long-sequence LLM training is bottlenecked by memory *and* communication
- Standard sequence parallelism (Megatron-style) partitions the sequence uniformly regardless of batch structure — every micro-batch participates in one large all-to-all group
- Large all-to-all groups scale poorly: communication cost grows with group size, so uniform partitioning wastes bandwidth even when the effective working set is smaller

## Key Contribution

- **Batch-aware grouping**: partition GPUs into disjoint sequence-parallel groups sized to the micro-batch — each group's all-to-all only spans the GPUs that actually share a micro-batch
- **Localized communication**: smaller all-to-all group size ⇒ less data moved per step and better overlap with computation
- **Zero semantic change**: identical model accuracy and memory usage versus baselines — pure scheduling/communication restructuring

## Technical Approach

1. Identify the micro-batch structure of your training loop (how sequences are grouped into micro-batches)
2. Partition the GPU pool into disjoint sequence-parallel groups, one per micro-batch size class
3. Run all-to-all exchanges *within* each group only — communication is localized to the GPUs sharing that micro-batch
4. Keep sequence partitioning within a group as in standard SP; the change is which GPUs form the communication group

## Results

- NVIDIA A100 cluster, Llama and Qwen model families
- End-to-end training time improved **1.17×–1.31×** vs standard sequence-parallel baselines
- Model accuracy: identical to baseline (no semantic change)
- Memory usage: unchanged — the win is purely communication-localization

## Relevance to Our Domain

- **Group size is a scheduling decision, not a fixed topology**: if your long-context training jobs show all-to-all-bound steps, check whether your SP groups are larger than the micro-batch structure requires — disjoint per-micro-batch grouping is a drop-in restructuring
- **Accuracy/memory-neutral optimizations** are the safest wins in production training pipelines: BASP changes communication topology only, so it can be adopted without re-validation of convergence behavior
- Complements our B300 multi-node field report (power/NCCL triage) and Windowed-MTP note — together they cover parallelism strategy (BASP), serving-side decoding (Windowed-MTP), and operational telemetry (B300)

## References

- Paper: https://arxiv.org/abs/2609.03151
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2609.03151
- Related work: Megatron-LM sequence parallelism (arXiv:2105.13120), FlexSP (ACM 2024)
