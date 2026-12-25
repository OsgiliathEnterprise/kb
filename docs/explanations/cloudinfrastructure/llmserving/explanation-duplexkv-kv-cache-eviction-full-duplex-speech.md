---
title: DuplexKV — Learning KV-Cache Eviction for Full-Duplex Speech Models
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: arXiv (2612.29415)
source_url: https://arxiv.org/abs/2612.29415
date: 2026-12-25
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# DuplexKV: Understanding and Learning KV Cache Eviction in Full-Duplex Speech Models

## Overview

Full-duplex spoken-dialogue models listen and speak at the same time. Every audio frame from either speaker adds key-value state to the cache, so cache memory grows with elapsed session time, including during silence rather than only while speech is being exchanged.

## Problem Statement

The cost of evicting a token depends on more than its recency. The paper examines what the cache contains on two full-duplex models, MiniCPM-o 4.5 and Raon-SpeechChat, and emphasizes that token content, accumulated attention and whether the token belongs to the user or the agent all affect eviction choices. A budgeted eviction policy can therefore damage the reply even when the next-token loss looks acceptable.

## Key Contribution

DuplexKV introduces a lightweight **L0-Gate**, trained jointly with the backbone under a fixed cache budget. The gate uses an L0-regularized objective and is combined with attention and recency at inference time. The paper also introduces **Judged Eviction Tuning (JET)**, which tunes the gate using an LLM judge's assessment of replies generated under eviction.

## Technical Approach

The analysis first characterizes cache contents on MiniCPM-o 4.5 and Raon-SpeechChat. The gate is then trained with the backbone so that eviction is optimized for the model rather than treated as an independent heuristic. At inference, the gate is combined with attention and recency signals; JET uses reply-level judgments to select the eviction policy.

## Results

On the user-interruption task of Full-Duplex-Bench, DuplexKV with JET achieves the highest judge score among the prior eviction policies evaluated on both backbones, including at small cache budgets. The reported advantage grows as conversations become longer. The abstract does not provide a single memory-savings or quality-loss percentage, so this note does not invent one.

## Relevance to Our Domain

The work is relevant to memory-constrained full-duplex speech serving. It also suggests an evaluation principle: measure the quality of complete replies under eviction, not only token-level loss, and test whether an eviction policy remains effective as a dialogue lengthens.

## References

- Paper: https://arxiv.org/abs/2612.29415 — *DuplexKV: Understanding and Learning KV Cache Eviction in Full-Duplex Speech Models*.
- DOI: https://doi.org/10.48550/arXiv.2612.29415
- Code linked by the arXiv page: https://github.com/jungwon-choi/DuplexKV
