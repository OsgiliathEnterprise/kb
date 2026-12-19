---
title: 'What, Where, and How: Universality of Concept Circuits in Code Language Models'
diataxis: Explanation
domain: ai-machine-learning
topic: llms-agents
source: arXiv
source_url: https://arxiv.org/abs/2607.21491
date: 2026-07-23
keywords:
- knowledge-base
- llms-agents
- ai-machine-learning
- explanations
---
# What, Where, and How: Disentangling the Roles of Task, Language, and Model in Code Model Representations

## Overview

This paper investigates whether independently trained code language models converge on similar internal representations for programming concepts. Using a controlled 2x2 experimental design — two programming languages (Python, Rust) crossed with two code models (Qwen2.5-Coder-7B, DeepSeek-Coder-V1-6.7B) — the study measures how 115 grammatical concepts are represented across all four combinations. The findings reveal a nuanced picture: models agree on *which* concepts get dedicated circuitry, but disagree on *where* those circuits sit and *how* they develop across layers.

## Problem Statement

Mechanistic interpretability has shown that individual neurons and circuits in language models can be associated with specific concepts. But a fundamental question remains: are these circuits universal properties of language modeling, or model-specific artifacts? If two independently trained models process the same concept using different internal mechanisms, that has implications for:

- Transferability of interpretability findings across models
- The possibility of model-agnostic steering or intervention
- Understanding what aspects of model internals are determined by the task vs. the architecture vs. the training data

## Key Contribution

- **Three-part answer to the universality question**:
  1. **What** earns dedicated circuitry is determined by the *task*: both models agree on which concepts receive circuits (Spearman ρ = 0.638 for Python, 0.673 for Rust, both p &lt; 10⁻⁷)
  2. **Where** circuits sit is determined by the *model*: Qwen processes concepts in layers 17-19, DeepSeek in layers 6-7
  3. **How** circuits grow across layers is determined by the *model*: Qwen shows an early spike for atomic concepts that DeepSeek lacks

- **Cross-language transfer**: Both models share neurons between Python and Rust (6/7 and 7/7 paired constructs), with DeepSeek sharing 1.94x more than Qwen — a direction no prior result predicted

- **Semantic clustering**: Qwen binds nine keywords of Rust's type-and-trait machinery into one tight neuron cluster (Jaccard 0.535 vs. null 0.112, p &lt; 0.001), revealing a semantic dimension invisible in surface syntax

- **Rust vs. Python**: Rust constructs receive 2-3x more concept-specific circuitry than Python equivalents in both models, suggesting that statically-typed languages demand more explicit internal representation

## Technical Approach

The study extends a concept-circuit extraction method to a 2x2 factorial design:

- **Languages**: Python (dynamically typed) and Rust (statically typed)
- **Models**: Qwen2.5-Coder-7B and DeepSeek-Coder-V1-6.7B
- **Concepts**: 58 Python concepts and 57 Rust concepts, measured identically across all four cells
- **Methods**: Concept-circuit extraction, ablation studies, linear probes, cross-model comparison
- **Validation**: Ablation and linear probes confirm that identified circuits are functional (not spurious correlations)

This is the smallest experimental design that cleanly separates task effects, language effects, and model effects.

## Results

| Dimension | Determined by | Finding |
|-----------|--------------|---------|
| What (which concepts get circuits) | Task | Strong agreement across models (ρ ≈ 0.65) |
| Where (which layers) | Model | Qwen: L17-19, DeepSeek: L6-7 |
| How (layer-wise growth) | Model | Qwen has early spike, DeepSeek does not |
| Cross-language sharing | Model | DeepSeek shares 1.94x more neurons than Qwen |

The key takeaway: universality is a property of *representational content* (what concepts matter), not of *computational organization* (how they're processed).

## Relevance to Our Domain

This paper advances mechanistic interpretability for code models, which are increasingly used in AI-assisted software development. Understanding which aspects of model internals are universal vs. model-specific is critical for building reliable interpretability tools, steering mechanisms, and safety interventions that work across different code models.

## References

- Paper: https://arxiv.org/abs/2607.21491
- PDF: https://arxiv.org/pdf/2607.21491
- Code: https://github.com/piotrwilam/Atlas2x2
- Dataset: https://huggingface.co/datasets/piotrwilam/Atlas2x2
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2607.21491
