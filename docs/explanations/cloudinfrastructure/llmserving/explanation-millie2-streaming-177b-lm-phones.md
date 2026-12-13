---
title: 'Millie 2: Streaming a 177-Billion-Parameter Language Model on Phones at Million-Token
  Context'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: Millie 2: Streaming a 177-Billion-Parameter Language Model on Phones
  at Million-Token (arXiv:2611.41874)'
source_url: https://arxiv.org/abs/2611.41874
date: 2026-12-01
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# Millie 2: Streaming a 177-Billion-Parameter Language Model on Phones at Million-Token Context

## Overview
Millie 2 runs a 177-billion-parameter language model with a million-token context on a phone with only 12 GB of RAM — even though the compressed weights and attention data together occupy 69.5 GB at that context length. It does so by treating the phone's RAM as a cache: streaming model weights in expert-by-expert based on predicted usage, and streaming attention history block-by-block with a residency-biased selection rule. The result is usable interactive speed (14.1 tokens/s short-context, 9.9 tokens/s answering over a million-token document) on an iPhone 18 Pro.

## Problem Statement
On-device serving of large MoE language models at long context is blocked by a simple arithmetic mismatch: the model's compressed weights plus its KV history far exceed device RAM. Weight-only quantization shrinks the parameters but not the attention state, and at million-token context the KV data alone dwarfs any single-layer budget. Existing offloading strategies were designed for CPU-GPU pairs with fast interconnects, not for a phone where every byte moved competes with compute for bandwidth and energy.

## Key Contribution
- **A working system**: 177B-parameter LM, 1M-token context, 12 GB RAM phone; 69.5 GB total working set (compressed weights + attention data) at that length; 14.1 tokens/s at short context and 9.9 tokens/s when answering a question about a million-token document on iPhone 18 Pro.
- **Predictive expert streaming**: the model streams its weights by predicting which experts each layer will use, and favors experts whose weights are already resident in RAM — an explicit residency-aware scheduling policy over MoE routing.
- **Residency-Biased Attention (RBA)**: a new mechanism for streaming attention data. An earlier layer's state scores a compact index of the full history, giving a bonus to blocks whose keys and values are already in RAM; missing blocks are fetched while earlier layers compute, and the destination layer then computes attention with the per-token keys and values of its selected blocks.
- **Quality recovery without retraining weights**: compressed weights stay fixed while their shared scales are trained under the same expert-selection constraints used on the phone, so the model is calibrated for the exact streaming regime it runs in.

## Results
- The resulting model scores close to its parent across reasoning, coding, instruction-following, and agentic benchmarks despite running far outside its memory envelope.
- Browser agents and Android agents were evaluated with model inference fully on the phones, demonstrating end-to-end agent utility at this scale.
- The methods make it practical to run a large language model at long context on a phone even when compressed weights plus attention history together exceed the phone's RAM by ~6×.

## Relevance to Our Domain
This is the device-side endpoint of our LLM-serving coverage: where server-side notes attack KV cost with compression, eviction, and disaggregation, Millie 2 attacks it with *streaming* — treating both weights and attention state as evictable, fetchable streams with residency-aware selection. RBA's core idea (bias attention selection toward what is already resident) is a general principle that could transfer to tiered-memory serving on servers (HBM↔DRAM↔NVMe). It also validates the KB's recurring theme that MoE sparsity is the enabling property for memory-constrained inference: expert prediction is what makes weight streaming predictable at all.

## References
- Paper: https://arxiv.org/abs/2611.41874
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.41874
- Author models (llmsforall org, Hugging Face): https://huggingface.co/llmsforall
