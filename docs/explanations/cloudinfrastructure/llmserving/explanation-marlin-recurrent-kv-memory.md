---
title: 'Marlin: Recurrent KV Memory for Looped Language Models'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: arXiv (2612.39723)
source_url: https://arxiv.org/abs/2612.39723
date: '2026-12-23'
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# Marlin: Recurrent KV Memory for Looped Language Models

## Overview
Marlin proposes a parameter-free recurrent key-value memory mechanism for looped language models. Looped models reuse shared Transformer blocks across tokens, but the paper reports that they achieve 0.0% accuracy on unseen zero-leakage two-hop queries without chain-of-thought.

## Problem Statement
Two bottlenecks are identified: hidden states leaving a loop lie off the input embedding manifold, and in-place updates do not provide KV slots that separate intermediate state from the prompt. These issues prevent later loops from reliably resolving a second hop without explicit CoT.

## Key Contribution
- Phase 1 projects hidden states onto the input embedding manifold using differentiable soft decoding.
- Phase 2 writes them into virtual prefix KV slots after the start token, allowing subsequent loops to use the stored intermediate state.
- A parameter-free recurrent KV memory mechanism intended for post-hoc adaptation of pretrained looped models.
- Evaluation of accuracy, causal swap behavior, composability, perplexity, and short-prompt decoding speed.

## Technical Approach
The two phases address different failure modes: manifold alignment handles the representation mismatch, while virtual prefix slots preserve intermediate state across loop iterations. The paper reports that raw hidden states in identical prefix slots yield zero accuracy, supporting the need for both components.

## Results
- Brief Marlin fine-tuning raises unseen accuracy to **95.5–99.6%** across four open-weight looped models, with **96–100% causal swap flips**.
- A single-slot variant reaches **85.2%** on Ouro without bridge supervision.
- Overwriting one fixed register on Markovian chains maintains **100% zero-shot accuracy up to 100 hops** after short-chain training.
- On unseen Wikipedia relations, conditioned composability rises to **83.0%**, real-entity swap sensitivity increases, and WikiText-2 perplexity decreases.
- On short prompts on an H100 GPU, four-slot decoding runs **6.3–7.0× faster** than fixed 24-token CoT.
- The paper also documents limits on GSM8K, CRUXEval, low-data Greek, sparse SOCRATES coverage, and unmasked Wikipedia swaps.

## Relevance to Our Domain
This is relevant to LLM serving and looped-model architectures because it connects recurrent state management with KV-cache design and the cost of explicit CoT. The reported speedup is specific to the tested short-prompt H100 setup and should not be generalized without evaluation.

## Open-weight models and serving quick start — 2026-12-29 RSS enrichment

The HackerNews item points to the separate [[simeronAI/marlin]] repository and its open-weight model family. The article reports Marlin-4B in Q4_K_M at 2.6 GB and Marlin-9B at 5.3 GB. It also claims a 66.0% six-exam average for Marlin-4B and 114.9 tokens/s on an Apple M4 Max; these are source-reported, setup-specific results and should not be compared directly with unrelated GPU benchmarks.

```bash
ollama run hf.co/SimeronAI/Marlin-4B --hidethinking
```

The repository README says llama.cpp needs version 1.2.0 or newer, with build 13368 or later for the fused tensors. The article's title claims that Marlin-4B beats Mistral-24B, but the accessible results are benchmark-specific; validate model behavior and speed on the intended deployment before adopting that claim.

![Marlin recurrent memory flow](marlin-recurrent-kv-memory.svg)

## References
- [Marlin paper on arXiv](https://arxiv.org/abs/2612.39723)
- [Marlin model repository from the RSS article](https://github.com/simeronAI/marlin)
- [Semantic Scholar metadata](https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.39723?fields=title,citationCount,year) (citationCount=0 at lookup)
