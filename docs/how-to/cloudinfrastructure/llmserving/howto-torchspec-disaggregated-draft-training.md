---
title: 'TorchSpec: A Framework for Disaggregated Speculative Decode Training'
diataxis: How-to Guide
domain: cloud-infrastructure
topic: llm-serving
source: arXiv
source_url: https://arxiv.org/abs/2612.40677
date: 2026-12-24
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- how-to
---
# TorchSpec: A Framework for Disaggregated Speculative Decode Training

## Overview
TorchSpec trains speculative-decoding draft models without materializing all target-model hidden states on storage. It separates target inference from draft training into independently sized GPU pools and streams the required states through a bounded-memory store. An offline replay mode supports draft algorithms that train for multiple epochs over the same samples.

## Problem Statement
Draft algorithms such as EAGLE-3 and DFlash need hidden states from a target model for every token. For a frontier target, generating those states can write tens of terabytes before training starts. Changing the target checkpoint or captured layers can require regenerating the dataset. Co-locating inference and training also ties their memory and capacity requirements together even when the bottleneck changes between workloads.

## Key Contribution
- Disaggregates target inference and draft training into independently sized GPU pools.
- Streams target states through a store with bounded memory instead of writing the full hidden-state dataset to storage.
- Adds offline replay for multi-epoch draft-training algorithms such as DSpark and DFlash.
- Demonstrates training of released Kimi-K3 drafts at context lengths up to 64K.

## Technical Approach and Procedure
1. Use the inference pool to generate target samples and the hidden states required by the draft algorithm.
2. Stream those states through the bounded-memory store so the training side can consume them without persisting the entire corpus.
3. Train the draft model in a separate GPU pool, allowing inference and training capacity to scale independently.
4. For algorithms that reuse samples across epochs, use offline replay to avoid regenerating hidden states for every pass.
5. Evaluate the resulting draft in serving and compare throughput with non-speculative decoding.

The related PyTorch and repository documentation describes the implementation as PyTorch-native and uses a Mooncake store for streaming hidden states between inference and training workers; this is implementation context, not an additional result claimed by the abstract.

## Results
- A single DSpark training run processed about 2.18 billion input tokens in 1.1K GPU-hours.
- The DFlash2 draft improved serving throughput over non-speculative decoding by 2.1× at concurrency 1 and 1.16× at concurrency 32.
- TorchSpec trained the released Kimi-K3 EAGLE-3, DFlash2, and DSpark drafts at context lengths up to 64K without writing hidden states to storage.

## Scaling evidence and implementation limits
- The paper's 300K-sample Kimi-K3 recipe would require 95.8 TB if DFlash/DSpark hidden states were materialized offline, compared with 319 TB at 1M samples.
- In the 64K colocation example, target weights plus draft training state and activations require 190 GiB per GPU, exceeding the 184 GiB available before KV cache allocation.
- Across 35 Kimi-K3 training runs, the authors allocated 11,773 GPU-hours; the default split was 32 target GPUs and eight trainer GPUs, and target inference accounted for 79% of allocated GPU-hours.
- One EAGLE-3 training set of 150.8M tokens would require 8.65 TB of offline storage.
- The paper recommends disaggregation when the target needs a multi-node deployment and pool capacities need independent scaling; it also notes that colocation can be sufficient when target and draft fit and their compute requirements are well matched.

## Relevance to Our Domain
This is relevant to LLM serving and training infrastructure. It addresses the data-movement and memory problem that often determines whether speculative-decoding draft models are practical at frontier scale, and it provides a concrete disaggregated architecture to compare with co-located pipelines.

## References
- Paper: https://arxiv.org/abs/2612.40677
- HTML: https://arxiv.org/html/2612.40677
- Implementation: https://github.com/lightseekorg/TorchSpec
- Related PyTorch article: https://pytorch.org/blog/torchspec-speculative-decoding-training-at-scale
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.40677

## Grounding
Checked on 2026-12-26 against the arXiv full HTML and the public implementation repository. The storage, memory, scaling, and workload details above come from the paper; earlier abstract-only grounding was upgraded to full-text verification.
