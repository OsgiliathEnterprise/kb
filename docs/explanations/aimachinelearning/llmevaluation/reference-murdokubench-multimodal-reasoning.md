---
title: 'MurdokuBench: Interactive Multimodal Reasoning with Verifiable Solutions'
diataxis: Explanation
domain: ai-machine-learning
topic: llm-evaluation
source: arXiv
source_url: https://arxiv.org/abs/2612.41301
date: 2026-12-24
keywords:
- knowledge-base
- llm-evaluation
- ai-machine-learning
- explanations
---
# MurdokuBench: Interactive Multimodal Reasoning with Verifiable Solutions

## Overview

MurdokuBench is a paired benchmark for testing whether agents can solve the same logic puzzle from text and from a screenshot, while retaining a verifiable unique solution. It contains 1,000 paired puzzles and 60 larger text puzzles; agents can inspect and edit the board and run code.

## Problem Statement

Multimodal reasoning can fail when a model transcribes a visual board incorrectly. A benchmark must therefore distinguish genuine visual reasoning from errors introduced by transcription and must check whether the resulting board still has the original unique solution.

## Key Contribution

- Paired text and screenshot presentations of the same puzzles.
- Interactive board editing and code execution for agents.
- Experiments on 160 medium and hard puzzles with an accurate description or the model's own transcription added to the first screenshot.
- A retrospective audit that checks whether each transcribed board preserves the original unique solution.

## Technical Approach

Agents place every person correctly and identify the culprit. The evaluation compares text and screenshot interfaces, tests the effect of an accurate description versus self-transcription, and uses padding of comparable length as a control. When no usable board can be built, the screenshot result is reused.

## Results

- Three models solved 98.1–98.7% of paired puzzles in a text interface, versus 47.3–71.0% in a screenshot interface.
- On 160 medium and hard puzzles, adding an accurate description to the first screenshot raised solve rates by 33–59 percentage points.
- Adding the model's own transcription changed results by +3.75 points for Qwen3.8 and −2.50 points for Qwen4; both 95% paired intervals included zero.
- In the retrospective audit, solution-preserving transcriptions were associated with 18 more solves for Qwen3.8 and 9 more for Qwen4, while solution-changing transcriptions were associated with 12 fewer and 13 fewer solves, respectively.

## Relevance to Our Domain

This is a reference benchmark for LLM evaluation and multimodal agent reliability. It shows why visual input, transcription fidelity, and solution uniqueness should be measured separately rather than collapsed into one score.

## References

- Paper: https://arxiv.org/abs/2612.41301
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.41301?fields=title,citationCount,year
