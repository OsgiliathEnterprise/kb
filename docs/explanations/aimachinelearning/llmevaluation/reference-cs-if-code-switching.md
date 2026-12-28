---
title: CS-IF — diagnosing instruction following under code-switching
diataxis: Explanation
domain: ai-machine-learning
topic: llm-evaluation
source: arXiv
source_url: https://arxiv.org/abs/2612.41238
date: 2026-12-24
keywords:
- knowledge-base
- llm-evaluation
- ai-machine-learning
- explanations
---
# Drift Is Easy, Parsing Is Hard: CS-IF under Code-Switching

## Overview
CS-IF is a benchmark for instruction following when a bilingual user mixes the same request with another language. It contains 5,977 conversations across ten language pairs, and every code-switched conversation has an English twin with the same task and the same code-checked constraints. Thirteen models were evaluated.

## Problem Statement
Models that follow instructions in English can fail when a bilingual user mixes languages. A single score hides the cause: the model may drift from the task, reply in the wrong language, or fail to parse a constraint regardless of response language. English-twin and code-switched evaluations must be compared to distinguish these failure modes.

## Key Contribution
- Provides matched English twins for code-switched conversations with shared tasks and code-checked constraints.
- Separates drift, wrong-language replies, and parsing failure.
- Tests whether requesting English replies or fine-tuning on verified English-twin answers repairs the gap.
- Releases data, verifiers, and code for reproducing the analysis.

## Benchmark Reference
| Element | Specification |
| --- | --- |
| Conversations | 5,977 |
| Language pairs | 10 |
| Models evaluated | 13 |
| Controls | English twin with same task and code-checked constraints |
| Failure decomposition | Drift, wrong-language reply, parsing failure |
| Repair methods | English replies and fine-tuning on verified English-twin answers |
| Artifacts | https://github.com/RamnathKumar181/CS-IF |

## Results
All 13 models perform worse under code-switching, by 24 to 56 percentage points. Drift dominates for French, Spanish, and Russian and grows with English performance. Parsing failure dominates for four Dravidian pairs in open-weight models, with native negation phrases contributing to part of it. Asking for English replies recovers at most 23% of the gap. Fine-tuning a model on its own verified answers to the English twins recovers 90 to 93% in three of four models and transfers to unseen language pairs.

These outcomes are specific to the evaluated models, language pairs, and repair procedure; they are not a guarantee for every multilingual system.

## Relevance to Our Domain
CS-IF is relevant to LLM evaluation because it shows why aggregate instruction-following scores are insufficient for multilingual agents. Matched English twins and code-checked constraints provide a concrete way to separate task drift from parsing failures and to test whether a repair transfers beyond the training language pairs.

## Benchmark construction and metrics

- Generation produced 6,000 conversations; 5,977 remained after constraint repair. The repair audit kept 74.5%, corrected 16.5%, and dropped 9.1% of constraints; 5.6% still had a detected defect, including 3.0% on the CS side.
- CSR is the fraction satisfying every constraint; SSR is the fraction without self-contradictions; CCSR requires both. Drift and parsing are reported separately so a single score does not hide the failure mode.
- The verified subset contains 5,476 pairs; the mean penalty rises from 42.8 to 44.3 percentage points, with all 130 model–language cells significant. Self-distillation uses 765 conversations.
- Repository layout: `dataset/`, `evaluation/`, and `remedy/`; MIT license; dataset also on Hugging Face.

## References
- Full text: https://arxiv.org/html/2612.41238v1
- Dataset: https://huggingface.co/datasets/RamnathKumar181/CS-IF
- Paper: https://arxiv.org/abs/2612.41238
- Data, verifiers, and code: https://github.com/RamnathKumar181/CS-IF
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.41238?fields=title,citationCount,year (citation count unavailable; extraction backend unavailable)
