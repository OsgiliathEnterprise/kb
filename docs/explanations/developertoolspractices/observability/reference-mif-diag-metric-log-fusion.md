---
title: 'MIF-Diag: LLM-based metric-log fusion for metrics-insufficient fault diagnosis
  in big-data platforms'
diataxis: Explanation
domain: developer-tools-practices
topic: observability
source: arXiv (2612.41219)
source_url: https://arxiv.org/abs/2612.41219
date: 2026-12-24
keywords:
- knowledge-base
- observability
- developer-tools-practices
- explanations
---
# MIF-Diag: LLM-based metric-log fusion for metrics-insufficient fault diagnosis in big-data platforms

## Overview

MIF-Diag is a fault-diagnosis approach for big-data platforms when metrics from a monitoring window do not provide enough information to distinguish fault types. It combines log evidence with complementary metric features and evaluates the method on a purpose-built HadoopMIF dataset.

## Problem Statement

Multimodal diagnosis often assumes that metrics and logs together are sufficient. In metrics-insufficient cases, removing or lacking discriminative metric information can make fault classification much harder. A benchmark that controls for this condition is needed to measure the value of log evidence and metric fusion.

## Key Contribution

- Defines metrics-insufficient faults (MIFs) and constructs HadoopMIF with paired metrics and logs from the same monitoring windows and collection groups.
- Proposes MIF-Diag, which tokenizes extracted features into a fixed-length embedding sequence for a pretrained LLM.
- Uses DoRA adapters for fault detection and transfers the learned parameters to initialize fault classification.

## Technical Approach

Features from logs and metrics are converted into a common sequence representation. The detection model is trained first, and its adapter parameters initialize the classifier when detection decisions are held fixed. Group cross-validation on HadoopMIF provides the main evaluation, with separate Spark data used for fault-detection training.

## Results

- Metrics alone achieve a mean Cause Macro-F1 of 41.89%.
- Joint metric-log inputs achieve 89.72%, an improvement of 11.49 percentage points over logs alone.
- With detection decisions fixed, adapter transfer improves Cause Macro-F1 by 1.30 points over direct classification training.
- After separate training on public Spark data, the detection model reaches 87.77% mean binary Macro-F1.

## Relevance to Our Domain

The note is useful for observability and diagnosis design: logs can carry complementary evidence when metrics are ambiguous, but the reported gains depend on the benchmark, adapter-transfer strategy, and evaluation split. It provides concrete metrics for comparison rather than a production deployment recipe.

## References

- Paper: https://arxiv.org/abs/2612.41219
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.41219?fields=title,citationCount,year
