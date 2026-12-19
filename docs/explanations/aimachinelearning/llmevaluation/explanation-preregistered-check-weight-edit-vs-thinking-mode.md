---
title: How Much of a Weight-Space Edit's Gain Does an Inference Configuration Recover?
  A Preregistered Check on Qwen3.5-0.8B
diataxis: Explanation
domain: ai-machine-learning
topic: llm-evaluation
source: 'arXiv: How Much of a Weight-Space Edit''s Gain Does an Inference Configuration
  Recover? (arXiv:2612.05890)'
source_url: https://arxiv.org/abs/2612.05890
date: 2026-12-03
keywords:
- knowledge-base
- llm-evaluation
- ai-machine-learning
- explanations
---
# How Much of a Weight-Space Edit's Gain Does an Inference Configuration Recover? A Preregistered Check on Qwen3.5-0.8B

## Overview
A **preregistered reproduction** of a high-profile November 2026 claim (MIT CSAIL: GPT-6 Astra editing 131,072 weights of Qwen3.5-0.8B without training lifted MATH-500 accuracy from 7.9% → 48.1% in thinking mode, attributed to repairing reasoning loops). The check adds the missing baseline — the model with thinking **off**, its default per the model card — and finds that **82% of the claimed gain is recoverable by simply changing the inference configuration**, no weight modification needed.

## Problem Statement
The original evaluation never reported thinking-off scores. When a benchmark number is produced under one inference configuration, a weight-edit "improvement" may be conflated with the effect of enabling a mode (extended reasoning) that the unedited model can also use.

## Findings
- Both original thinking-on scores **reproduced** (7.9% unedited, 48.1% edited).
- Unedited model in the model card's **non-thinking** configuration: **43.4%** — recovering 82% of the 7.9→48.1 gap.
- Edited thinking-on keeps a **+7.85 point** advantage over that baseline (beyond the preregistered 5-point margin) but generates **5.9× more tokens per answer**.
- With thinking **off**, edited vs unedited models are **statistically equivalent** within the margin.
- Conclusion: on MATH-500 the edit's measured benefit is concentrated in the tested thinking-enabled configuration; most of the "gain" is an inference-time knob.

## Methodological Takeaways (the reusable part)
1. **Preregistration of reproduction studies** — fix the hypothesis, baseline set, and significance margin before running; here a 5-point margin decided the verdict.
2. **Configuration baselines belong in edit claims**: any weight-editing/improvement result must report the unedited model across the model card's documented inference configurations, not just the flattered one.
3. **Cost-normalize**: a token-count inflation of 5.9× is a real cost hidden in an accuracy-only headline.
4. Thinking-mode toggles act as a confounder for any reasoning-benchmark delta (MATH-500, GSM8K-style suites).

## Relevance to Our Domain
Feeds our llm-evaluation coverage on benchmark validity and the growing literature on model-editing claims (ROME/MEMIT-line and LLM-driven editors). It is a template for how our own AI-assisted dev and model-selection evaluations should control for inference configuration before crediting a model modification.

## Publication Detail (KB enrichment, 2026-12-07)
- Author: Theodore O. Cochran (single author)
- arXiv:2612.05890 [cs.CL] (cross-list cs.LG), submitted 3 Dec 2026; 7 pages
- Also released as A4A Technical Report A4A-TR-2026-005, version 2
- Preregistration: https://osf.io/w4g7u (DOI 10.17605/OSF.IO/W4G7U); per-answer outputs and frozen code: https://osf.io/3r9vq

## References
- Paper: https://arxiv.org/abs/2612.05890 (DOI: 10.48550/arXiv.2612.05890)
- Preregistered protocol: https://osf.io/w4g7u
- Reproduction artifacts (outputs + frozen code): https://osf.io/3r9vq
