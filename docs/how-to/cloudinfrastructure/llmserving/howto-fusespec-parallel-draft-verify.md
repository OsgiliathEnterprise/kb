---
title: 'FuseSpec: Draft and Verify in Parallel with a Unified Model'
diataxis: How-to Guide
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: FuseSpec: Draft and Verify in Parallel with a Unified Model (arXiv:2612.37709)'
source_url: https://arxiv.org/abs/2612.37709
date: '2026-12-23'
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- how-to
---
# FuseSpec: Parallel Drafting and Exact Verification with One Unified Model

## Overview

FuseSpec reduces the separation between a speculative decoder's drafter and its target model. Instead of relying only on a separate lightweight drafter, it equips the frozen target model with a LoRA adapter and uses one forward pass both to verify the current proposal and to prepare a provisional proposal for the next round. Exact target verification remains the authority for which tokens are committed.

## Problem Statement

Auxiliary drafters are cheap, but their limited capacity can produce weak proposals and therefore limit speculative-decoding speedups. Drafting and verification also tend to be sequential: the next proposal cannot be prepared until the current round is known. FuseSpec targets both limitations by reusing target-model computation and drafting features.

## Key Contribution

- A frozen target model is augmented with a LoRA adapter for parallel token drafting.
- Draft features such as confidence are used to estimate likely acceptance lengths.
- A lightweight micro-verifier selects prefixes for selective next-round drafting.
- Next-round drafting proceeds provisionally in parallel with exact verification of the current round.
- Exact target verification determines committed tokens, preserving the target distribution.

## Technical Approach

The practical workflow is to (1) attach the drafting adapter to the target model, (2) produce a proposal, (3) run the target verification pass while using draft features to choose a provisional next prefix, and (4) commit only tokens accepted by exact verification. The micro-verifier guides drafting; it does not replace the target model's acceptance test.

## Results

On SPEED-Bench with target models from 8B to 27B parameters, the abstract reports average decoding speedups of 30–51% over DSpark. At 16K context, the reported speedup is 46–79%, while additional parameters are reduced by 34–64%. These figures are specific to the reported benchmark and model set.

## Relevance to Our Domain

This is directly relevant to LLM serving: it aims to improve decoding throughput without requiring a wholly separate high-capacity drafter. The LoRA adapter and micro-verifier also raise implementation questions about adapter management, kernel fusion, and measurement of acceptance quality.

## References

- Paper: https://arxiv.org/abs/2612.37709
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.37709
