---
title: 'Symbal: Detecting Systematic Misalignments in Model-Generated Captions'
diataxis: Explanation
domain: ai-machine-learning
topic: llms-agents
source: arXiv
source_url: https://arxiv.org/abs/2607.15216
date: 2026-07-16
keywords:
- knowledge-base
- llms-agents
- ai-machine-learning
- explanations
---
# Symbal: Detecting Systematic Misalignments in Model-Generated Captions

## Overview

Symbal is a method and benchmark for detecting systematic misalignments in multimodal large language model (MLLM) generated image captions. A systematic misalignment occurs when a recurring captioning error is closely tied to the presence of a specific visual feature in the paired image. The system uses a dual-stage pipeline with off-the-shelf foundation models to identify these patterns and summarize findings in natural language. The work was accepted at ICML 2026.

## Problem Statement

Multimodal LLMs frequently introduce errors when generating image captions, creating misaligned image-text pairs that can propagate through downstream training data. Existing approaches to caption quality assessment focus on individual errors or aggregate metrics, but they don't identify *systematic* patterns — recurring errors that are triggered by specific visual features. This matters because:

- Systematic errors indicate fundamental model weaknesses that can be targeted for improvement
- They contaminate training data at scale, not just in isolated cases
- Detecting them without access to the underlying MLLM is important for auditing third-party models
- Current benchmarks don't separate caption quality from other multimodal capabilities

## Key Contribution

- **Systematic misalignment detection task**: A formally defined problem of identifying recurring captioning errors tied to specific visual features
- **Symbal method**: A dual-stage pipeline using off-the-shelf foundation models (no custom model training required)
- **SymbalBench**: A benchmark of 1.7 million image-text pairs across two domains (natural and medical images), organized into 420 vision-language datasets with annotated systematic misalignments
- **Natural language summarization**: Results are presented as human-readable descriptions of detected misalignments

## Technical Approach

Symbal operates in two stages:

1. **Detection stage**: Uses foundation models to scan image-text pairs and identify patterns where specific visual features consistently correlate with captioning errors
2. **Summarization stage**: Converts the detected patterns into natural language descriptions that explain what systematic misalignment was found and which visual features trigger it

The system works without access to the underlying MLLM's weights or internal states — it operates purely on the input images and output captions.

## Results

| Metric | Value |
|--------|-------|
| Datasets correctly identified | 63.8% |
| Improvement over closest baseline | ~4x |
| Benchmark size | 1.7M image-text pairs |
| Domains covered | Natural images, Medical images |
| Datasets in benchmark | 420 |

Real-world evaluations confirmed:
- Symbal accurately surfaces systematic misalignments in captions from four different MLLMs
- Symbal is effective for auditing off-the-shelf image-caption datasets
- The method generalizes across domains (natural and medical imagery)

## Relevance to Our Domain

This work is directly relevant to AI data quality and model evaluation. As MLLMs generate increasing amounts of synthetic training data, the ability to audit caption quality at scale — without needing model access — is critical. Systematic misalignments represent a class of errors that compound over time in training data, making them particularly dangerous. The SymbalBench benchmark provides a standardized way to evaluate caption auditing methods. For our KB, this connects to the broader topic of multimodal model reliability and data quality assurance.

## References

- Paper: https://arxiv.org/abs/2607.15216
- Code: https://github.com/Stanford-AIMI/Symbal
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2607.15216
