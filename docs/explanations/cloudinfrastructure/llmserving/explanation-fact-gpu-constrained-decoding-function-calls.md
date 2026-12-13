---
title: 'FACT: High-throughput Constrained Decoding for Agent Function Call Serving
  via GPU Acceleration'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: FACT: High-throughput Constrained Decoding for Agent Function Call
  Serving (arXiv:2612.09790)'
source_url: https://arxiv.org/abs/2612.09790
date: 2026-12-08
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# FACT: High-throughput Constrained Decoding for Agent Function Call Serving via GPU Acceleration

## Overview
FACT (Function-Call Acceleration via Constrained decoding on the GPU, 2026-12-05) moves structured-output enforcement for **function calling** entirely onto the GPU, removing the host-device synchronization that throttles existing constrained-decoding engines. It is the first constrained decoder for function calls fully executed on GPU, reaching **2.16–2.74× the aggregate throughput of XGrammar** on AMD MI325X.

## Problem Statement
Agentic workloads are shifting from free-form text to **schema-constrained function-call generation**, where decoding must respect context-free grammars (typically JSON-schema-derived) token by token. Existing engines maintain the grammar state machine on the host and copy token masks to the device each step — the per-token host↔device sync caps throughput, and function-call serving is becoming a dominant workload shape.

## Key Contribution
- **First fully-GPU constrained decoder for function calls**: the schema is compiled into a finite-state machine organized as a **trie**, which is transferred to and maintained on the device.
- **O(1) mask updates**: a persistent bitmask buffer is updated in place instead of re-materializing a token mask per step from host-side state.
- **Speculative bitmask decoding with adaptive tree depth**: instead of one hot token per step, FACT speculatively decodes along a trie path, adapting the speculation depth to the structure, amortizing per-step overhead.
- End-to-end validation on an **AMD MI325X** accelerator.

## Technical Approach
Schema → trie-shaped FSM resident on GPU memory. At each decode step, the current trie node indexes into the persistent bitmask buffer (O(1) update, no host round-trip); logits are masked device-side. Speculation walks multiple trie levels ahead along likely paths, with adaptive depth control, verifying tokens against the automaton before commit — combining grammar-aware speculation with the same exactness guarantees as standard constrained decoding.

## Results
Aggregate decode throughput **2.16–2.74× XGrammar** (the de-facto open constrained-decoding engine) on AMD MI325X, for function-call workloads.

## Relevance to Our Domain
Function-call serving is the core workload of agent platforms; constrained decoding sits on every tool-call hot path, so a 2–3× throughput lift directly translates into cheaper agent fleets. Notable as AMD-GPU (ROCm) systems work in a serving stack usually optimized for CUDA, and as a template: keep automaton state device-resident, treat host sync as the enemy. Related prefix-cache/scheduling notes live in this topic.

## References
- Paper: https://arxiv.org/abs/2612.09790
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.09790
