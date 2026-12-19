---
title: DuplexKV — Cross-Component Budgeted KV Eviction for Full-Duplex Speech LLMs
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: arXiv (2612.29415)
date: 2026-12-19
---
# DuplexKV: KV Cache Eviction under Per-Component Memory Budgets for Full-Duplex Speech LLMs

## Overview
Full-duplex spoken dialogue models (the class behind "GPT-Live"-style products) must listen, think and speak at the same time, which multiplies KV-cache pressure compared to turn-based text chat. DuplexKV is the first KV-eviction scheme designed for this regime: instead of one global cache budget, it treats the duplex architecture as three KV-producing components — the user stream, the agent stream and a time-synchronized fusion component — and allocates a separate memory budget to each.

## Problem Statement
Existing KV eviction is "flat": a single budget is shared blindly across all cached state. In a duplex model, the three streams have very different sensitivity to pruning — losing user-audio context corrupts comprehension, while pruning agent-side state distorts the generated response. Flat eviction also has no notion of *when* a token was produced, so it cannot preserve state needed for upcoming decoding steps.

## Key Contribution
- **Cross-component coreset selection**: each component gets its own budget, and eviction picks one coherent subset per component rather than pruning tokens uniformly.
- **Decoding-phase-aware scoring**: token importance is scored against the current decoding phase (listen / think / speak), so state that the *next* steps need is protected.
- **Audio-aware attention scoring**: attention mass is computed over audio-token *frames* (a speech-native refinement of text-only attention heuristics).
- Evaluated on four duplex-speech benchmarks: **32.4% KV memory saved with 2.1 percentage points of quality loss** — an order-of-magnitude better quality retention than flat eviction at the same budget.

## Technical Approach
The system partitions the KV cache by architectural component, applies component-specific importance scoring (attention over audio frames plus phase-conditioned utility), and solves a per-component subset selection under budget. Because budgets are explicit per component, operators can also trade memory between streams per use case (e.g. more user-stream memory for noisy environments).

## Results
- Four duplex speech benchmarks, consistent gains over baselines.
- 32.4% KV memory reduction at only 2.1 pt quality drop; flat eviction degrades far more at equal budgets.

## Relevance to Our Domain
KV-cache management is the dominant lever for GPU memory cost in speech/multimodal serving. DuplexKV extends the per-component budgeting idea (already seen in text serving stacks like TwinCore and UnifiedKV) to audio-native architectures, and its phase-aware scoring is directly reusable for any multi-stream agent runtime.

## References
- Paper: https://arxiv.org/abs/2612.29415
- Related KB notes: explanation-twincore-bitwise-exact-cpu-gpu-moe-serving, explanation-unifiedkv-cross-phase-kv-cache-pooling
