---
title: The Language Energy Tax — Per-Language Token Overhead in LLM Inference
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: arXiv
source_url: https://arxiv.org/abs/2612.18774
date: 2026-12-14
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# Language Energy Tax: Measured Cost of Non-English Inference

## Overview

Ruf & Detyniecki (PSL/CRI, AAAI-27 track) formalize a serving-side inequity: under a fixed input/output character budget, low-resource languages consume more tokens than English, and since GPU energy scales with tokens, under-resourced languages pay an extra compute-and-energy "tax" for the same semantic work. The paper's value is that it *measures* the tax end to end — tokenizer overhead plus measured joules per token — and shows the tax is fully mediated by token counts, not by any language-specific compute property.

## Measurement Setup

- Corpus: FLORES+ (997 parallel English sentences) expanded to 14 languages, fixed character budget (46,726 source characters).
- Tokenizers: 6 open models (LLaMA-3-8B, Mistral-7B, Gemma-2-9B, DeepSeek-R1-Distill-Qwen-14B, Phi-4, Qwen2.5-7B); counts are tokenizer-deterministic.
- Energy: NVIDIA A100, 5 open models, 4 precision levels, direct GPU power measurement.
- Companion experiment: 7 LLMs × 4 multilingual datasets measuring answer-quality degradation from language choice.

## Key Reference Numbers

| Quantity | Measured value |
|----------|---------------|
| Average token overhead vs. English | **1.46×–2.96×** across tokenizers (16–196% extra tokens) |
| Worst case | **8.14×** (Thai under DeepSeek-R1-Distill) |
| Chinese overhead | 0.94×–1.89× — sign flips with tokenizer vocabulary; not uniformly penalized |
| Energy per **completion** token | **4.1–4.5 J** |
| Energy per **prompt** token | 0.02–0.05 J (~100× cheaper) |
| Token count → energy variance explained | **R² = 0.926–0.989** (6/7 models) |
| Added explanatory power of language indicator | ≤ **0.061 pp** R² |
| Per-request tax for English-prompted low-resource tasks | 0.86×–1.38× energy vs. native-language baseline |

## Interpretation

Because the language indicator adds ~nothing beyond token count, the tax is a **tokenizer artifact**, and it concentrates in *output*: energy per generated token dwarfs per-prompt-token energy, so languages that are verbose *on the output side* are penalized most. Secondary finding: language choice also degrades quality — e.g., wrapping questions in Chinese prompts made gpt-4o-mini answer 61% of Indic-language questions in the wrong language, cutting MLQA F1 from 0.779 to 0.447 — so naive "prompt in a high-resource language" workarounds trade energy for accuracy.

## Relevance to Our Domain

For capacity planning and green-AI SLOs on multilingual serving: energy budgets should be kept in *token* units with language-mix profiles, not per-request averages. Design levers this suggests: tokenizer-aware model selection per language market, output-verbosity control, and measuring cost dashboards per language cohort rather than globally.

## References

- Paper: https://arxiv.org/abs/2612.18774
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.18774
