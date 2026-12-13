---
title: 'A Memory You Can''''t Recall Is No Memory at All: MEMENTO for Query-Agnostic'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: A Memory You Can''''t Recall Is No Memory at All: MEMENTO for Query-Agnostic
  (arXiv:2612.10360)'
source_url: https://arxiv.org/abs/2612.10360
date: 2026-12-08
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# A Memory You Can't Recall Is No Memory at All: MEMENTO for Query-Agnostic KV Cache Compression in Multi-Turn Inference

## Overview
MEMENTO (2026-12-05) is a **training-free, query-agnostic KV-cache compression method for multi-turn decoding**. The key insight: compression decisions made during *generation* cannot depend on a future query that doesn't exist yet — yet most strong compression methods are query-aware and therefore only valid at prompt prefill. MEMENTO retains ~**30% of the KV cache while preserving 99.8% of the full-cache accuracy** on LongBench, and beats query-aware methods precisely in the regime they fail: questions arriving *later* in the conversation.

## Problem Statement
Long conversations make KV-cache memory a primary bottleneck. Query-aware pruning is attractive but structurally mismatched to multi-turn chat: during the assistant's generation there is no upcoming query to condition on, so any scheme that assumes one silently breaks the moment the user asks their next question.

## Key Contribution
- Formulates **query-agnostic compression as a distinct problem** from prompt-phase compression, with its own evaluation regime (query arrives after generation).
- **Two-stage token selection**:
  1. **Static stage** — estimate each token's *structural fragility* from its contribution to the attention pattern; prune tokens whose removal least disturbs attention.
  2. **Dynamic stage** — a **budget-constrained dynamic update scheme** that revises which tokens are kept as generation proceeds, under a fixed cache budget.
- **Training-free** — no fine-tuning, no architectural change; operates at decode time.
- Cross-evaluation: under late-arriving queries, MEMENTO outperforms query-aware baselines whose accuracy was tuned for known-query settings.

## Technical Approach
Fragility is measured by how much a token contributes to the attention distribution (tokens that anchor many attention sinks/paths are fragile and kept). The dynamic stage re-solves which entries occupy the fixed budget as new tokens stream in, so early pruning mistakes can be corrected mid-generation rather than frozen in. Evaluation spans LongBench plus multi-turn suites, comparing against query-aware methods both when the query is known upfront and when it arrives late.

## Results
- **~30% cache retention → 99.8% of full-cache accuracy** on LongBench.
- Superior to query-aware compression under **unknown/future queries**, confirming the query-agnostic framing matters operationally.

## Relevance to Our Domain
Multi-turn chat and agent sessions are the dominant serving shape; KV budgets decide concurrency and cost. A training-free decode-time compressor that stays accurate under unseen future queries slots directly into paged-attention serving stacks — and its evaluation protocol (query-after-generation) is the honest way to benchmark KV compression for chat/agents. Companion: Aggron, MosaicKV, XPool notes in this topic.

## References
- Paper: https://arxiv.org/abs/2612.10360
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.10360
