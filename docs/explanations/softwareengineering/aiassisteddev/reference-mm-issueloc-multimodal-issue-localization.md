---
title: 'MM-IssueLoc: Multimodal Repository-Level Issue Localization Benchmark'
diataxis: Explanation
domain: software-engineering
topic: ai-assisted-dev
source: arXiv
source_url: https://arxiv.org/abs/2607.15205
date: 2026-07-16
keywords:
- knowledge-base
- ai-assisted-dev
- software-engineering
- explanations
---
# MM-IssueLoc: Multimodal Repository-Level Issue Localization Benchmark

## Overview

MM-IssueLoc is a controlled benchmark and evaluation protocol designed to measure how well AI systems can localize software issues in code repositories when visual evidence (screenshots, error dialogs, UI states, logs) is present alongside text descriptions. Unlike existing benchmarks that evaluate end-to-end repair (which conflates localization with patch synthesis), MM-IssueLoc isolates the localization task and provides paired text-only vs. with-image evaluations to determine whether visual input actually helps.

## Problem Statement

Real-world repository issues routinely contain visual evidence — screenshots of bugs, error dialogs, rendered UI states, and log outputs. However, repository-level issue localization has been evaluated almost exclusively as a text-only task. Existing multimodal software engineering benchmarks evaluate end-to-end repair, which entangles localization accuracy with downstream patch generation quality. This makes it impossible to determine whether visual evidence helped, hurt, or was simply ignored by the system.

## Key Contribution

- **652 issue-PR instances** across 23 programming languages
- **7 image categories** annotated (screenshots, error dialogs, UI states, logs, etc.)
- **4 relevance levels** for image-to-issue relationship
- **File-level and function-level gold labels** for precise evaluation
- **Paired evaluation protocol**: text-only vs. with-image comparisons
- **VCE-based diagnostics**: converts images into structured textual evidence for analysis

## Technical Approach

The benchmark provides:

| Component | Description |
|-----------|-------------|
| Dataset | 652 issue-PR pairs across 23 languages |
| Image annotations | 7 categories, 4 relevance levels |
| Gold labels | File-level and function-level localization targets |
| Evaluation modes | Text-only, with-image, and paired comparison |
| Diagnostics | VCE-based image-to-text conversion for analysis |

Two evaluation systems were tested:
1. **MM-IssueLoc-VL-Emb**: A controlled multimodal retriever using vision-language embeddings
2. **LLM-based agents**: Direct evaluation of language model agents on the localization task

## Results

| System | File Acc@5 | Function Acc@10 |
|--------|-----------|-----------------|
| Strongest agent | 38.96% | 22.45% |
| Strongest retriever | — | 33.86% |

Key findings:
- High localization scores on text-dominant SWE benchmarks do not transfer cleanly to multimodal issue localization
- Existing systems remain far from reliable multimodal repository localization
- The benchmark enables measuring whether visual evidence actually contributes to localization accuracy

## Relevance to Our Domain

This benchmark fills a critical gap in AI-assisted software engineering evaluation. As coding agents become more capable, understanding how they handle multimodal inputs (text + images) is essential. MM-IssueLoc provides a controlled environment for testing this specific capability, separate from downstream code generation quality. It's particularly relevant for evaluating tools like GitHub Copilot, Cursor, and other AI coding assistants that receive issue reports containing screenshots and error images.

## References

- Paper: https://arxiv.org/abs/2607.15205
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2607.15205
