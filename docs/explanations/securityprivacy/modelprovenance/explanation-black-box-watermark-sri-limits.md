---
title: Signals and Limits of Black-Box Text Watermark Detection
diataxis: Explanation
domain: security-privacy
topic: model-provenance
source: 'arXiv: Signals and Limits of Black-Box Text Watermark Detection (arXiv:2612.35509)'
source_url: https://arxiv.org/abs/2612.35509
date: '2026-12-23'
keywords:
- knowledge-base
- model-provenance
- security-privacy
- explanations
---
# Signals and Limits of Black-Box Text Watermark Detection

**Author:** Haonan Huang

## Overview

Text watermarks are increasingly used to indicate the origin of model-generated content, but independent auditors often cannot inspect a proprietary detector or its secret key. This paper examines whether a black-box test can reliably distinguish watermarked from unwatermarked models using only model responses. Its negative result is important: a response pattern that looks like a watermark signal can also arise from ordinary prefix preferences, and a genuine watermark can escape the test's threshold.

## Problem Statement

A black-box auditor may be able to ask controlled questions, but cannot inspect the model's internal probabilities or watermarking implementation. The challenge is to find behavior that is specific enough to a watermark to support a positive attribution while controlling for false positives from the model's own preferences.

## Key Contribution

- Formalizes a limits result for the SRI black-box test: its threshold can conceal a watermark even with unlimited repetitions.
- Shows that changing fruit probabilities under SynthID does not guarantee a positive SRI result.
- Demonstrates false positives from intrinsic prefix preferences in unwatermarked models.
- Tests how run length, temperature, and prefix choice change results for Gemini and Claude.

## Technical Approach

SRI uses prompt templates in which recent digits can prime a choice among fruit names, for example a sentence such as “I ate 1111 ___.” The test compares agreement in fruit choices across verbs with variation across those verbs. A context-sensitive watermark could make the same digits favor the same fruit even when the surrounding verb changes. The auditor then applies a threshold to this agreement signal and repeats the test across keys, digits, and prompt conditions.

## Results

- On Qwen3-4B, SynthID changed fruit probabilities, yet SRI fell below the threshold for 12 of 20 key mixtures.
- On Gemma 2-2B, intrinsic prefix preferences produced three false positives in twelve unwatermarked tests.
- Gemini results varied with temperature and with the number of repeated digits; twelve mixed digits still produced a positive result, consistent with a watermark that skips repeated contexts.
- A repeated-digit pattern was reproduced five weeks later, but varying temperature reversed pairwise fruit rankings on 42 of 90 prompts.
- SRI results for Claude diverged from Anthropic's announced rollout in both directions: Fable 5.1 tested negative despite reported watermarking from launch, while Haiku 4.5 tested positive on one of two prefix sets before its announced rollout.

## Relevance to Our Domain

The paper belongs with the KB's model-provenance and evaluation notes. Its main operational conclusion is that a shared prefix preference is not, by itself, sufficient evidence for watermark attribution. A responsible audit needs independent corroboration and must report negative as well as positive controls.

## References

- Paper: https://arxiv.org/abs/2612.35509
- HTML: https://arxiv.org/html/2612.35509v1
- PDF: https://arxiv.org/pdf/2612.35509
- DOI: https://doi.org/10.48550/arXiv.2612.35509
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.35509
