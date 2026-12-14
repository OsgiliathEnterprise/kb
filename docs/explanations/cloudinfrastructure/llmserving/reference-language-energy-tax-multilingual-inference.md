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

## Formal Definition

Token overhead: Ω(ℓ,T) = N(ℓ,T) / N(r,T) for semantically parallel content under tokenizer T, with reference language r = English. Ω > 1 means excess token burden and **directly predicts context consumption** (half the effective context window at 2× tokens). Its *energy* implication is conditional — it approximates the energy ratio only when completion terms are comparable or prefill dominates (tested in the short-generation regime). Built on prior token-inflation measures (Petrov et al. 2023; Kanjirangat et al. 2025) and cost-asymmetry evidence (Ahia et al. 2023).

## Key Reference Numbers

| Quantity | Measured value |
|----------|---------------|
| Average token overhead vs. English | **1.46×–2.96×** across tokenizers (o200k_base lowest, DeepSeek highest) |
| Worst case | **8.14×** (Thai under DeepSeek); Hindi 6.00× DeepSeek / 4.79× cl100k; Arabic 3.81× DeepSeek / 3.03× cl100k |
| Mandarin overhead | 0.94×–1.89× — sign flips with tokenizer vocabulary; not uniformly penalized |
| CJK/Indic mitigation by CJK-strong tokenizers | Qwen2.5 vs cl100k: −44.8% Mandarin, −36.9% Japanese, −40.1% Thai; BLOOM: −50.2% Mandarin, −72.7% Hindi; Llama: −49.3% Thai, −47.1% Hindi |
| Energy per **completion** token | **4.13–4.51 J** |
| Energy per **prompt** token | 0.019–0.046 J (~100× cheaper) |
| Token count → energy variance explained | **R² = 0.926–0.989** (6/7 models); adding a non-native language indicator moves R² by ≤ 0.061 pp |
| Residual language effects | Small but real for 3/7 models: Llama −0.86 J, Qwen −1.51 J, Yandex −1.02 J (HC3-robust CIs exclude 0) |
| Per-request tax, non-native prompting | 0.86× (Typhoon TH→AR) to 1.38× (EXAONE KO→AR) Joules/sample |
| Fleet scale (1M requests, GPU-board kWh) | e.g. Typhoon 33.2/28.5, EXAONE 15.0/20.7 native/non-native (lower bounds — exclude CPU/memory/cooling) |

## Interpretation

Because the language indicator adds ~nothing beyond token count, the tax is a **tokenizer artifact**, and it concentrates in *output*: energy per generated token dwarfs per-prompt-token energy, so languages that are verbose *on the output side* are penalized most. Secondary finding: language choice also degrades quality — e.g., wrapping questions in Chinese prompts made gpt-4o-mini answer 61% of Indic-language questions in the wrong language, cutting MLQA F1 from 0.779 to 0.447 — so naive "prompt in a high-resource language" workarounds trade energy for accuracy.

## Relevance to Our Domain

For capacity planning and green-AI SLOs on multilingual serving: energy budgets should be kept in *token* units with language-mix profiles, not per-request averages. Design levers this suggests: tokenizer-aware model selection per language market, output-verbosity control, and measuring cost dashboards per language cohort rather than globally.

## Scope & Limits

Results apply to **short prompts** (72–604 prompt tokens, 1st–99th pct 97–469) on **dense, non-reasoning models**, one hardware platform (single A100), GPU-board power only (no CPU/memory/cooling), LLM-judge quality without human validation. Decode dominates energy at these lengths; longer contexts can shift the balance to prefill (quadratic attention, KV-cache). MoE/reasoning models are out of scope. Absolute joule figures are setting-specific lower bounds — not pricing/policy inputs without broader replication.

## Reproducibility

Portable code for all four experiments, LLM-as-judge evaluation, and derived CSVs: https://github.com/borisruf/language-energy-tax

## References

- Paper: https://arxiv.org/abs/2612.18774
- HTML full text: https://arxiv.org/html/2612.18774
- Code/data: https://github.com/borisruf/language-energy-tax
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.18774
