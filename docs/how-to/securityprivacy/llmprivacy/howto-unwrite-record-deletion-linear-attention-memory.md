---
title: 'Unwrite: Deleting Records from Linear Attention Memory without Replay'
diataxis: How-to Guide
domain: security-privacy
topic: llm-privacy
source: 'arXiv: Unwrite: Deleting Records from Linear Attention Memory without Replay
  (arXiv:2612.04321)'
source_url: https://arxiv.org/abs/2612.04321
date: 2026-12-03
keywords:
- knowledge-base
- llm-privacy
- security-privacy
- how-to
---
# Unwrite: Deleting Records from Linear Attention Memory without Replay

## Overview

Unwrite is a technique for deleting a specific record that an LLM assistant read at inference time — for example when a user pastes sensitive or incorrect data into context — without reprocessing everything that came after it. It targets **linear attention** models (Gated DeltaNet and similar), where every token is mixed into fixed-size recurrent state and there are no per-token keys/values to simply drop, as softmax attention allows.

## Problem Statement

Inference-time record deletion matters for assistants: a user may enter wrong or sensitive information that must be forgotten before the next response. Two existing remedies each fail in a different way:

1. **Replay** — reprocess everything read *after* the record with it removed. Correct but expensive: cost grows with session length, and you need the original text plus a checkpoint.
2. **Subtract-and-forget** — save the record's state contribution at read time and subtract it later. Cheap, but it misses the record's *effect on later tokens*: in a recurrent model, every subsequent token was computed from a state that already included the record, so removing the raw contribution leaves contaminated downstream state.

## Key Contribution

- **Shadow-state method**: maintain a copy of the recurrent state that *skips* the record, running it alongside the real state as the model reads text. The difference between the two states is stored at **low rank**.
- Because the shadow copy processes every later token in the same forward pass, it captures exactly how the record influenced downstream tokens — the part subtract-and-forget misses.
- At deletion time, applying the fix is **one low-rank addition** to the current state: no text, no checkpoint, no reprocessing. On purely recurrent models this equals full-rank replay in effect.

## Technical Approach (how it works)

1. **At read time**, when a record enters context, start a shadow copy of the model's recurrent state and run both states over all subsequent tokens in the same forward pass — the real state includes the record, the shadow skips it.
2. **Track the delta**: store `Δ = state_with_record − state_without_record` at low rank (the difference is empirically low-rank, so this is cheap).
3. **At deletion time**, add the current Δ back into the live state (equivalently: replace the contaminated state with the record-free one). One addition; measured at ~1.4 ms on Gated DeltaNet 1.3B.

The cost model inverts the usual one: the extra work happens *during reading* (hidden in normal inference), so deletion itself is nearly free — versus replay, whose cost lands exactly when you need it.

## Results

- **Matches replay** on answers across three linear attention models — full correctness at a fraction of the cost.
- **Removes more of the record's effect than attention masking** on a hybrid model (softmax + linear layers).
- **Speed**: ~1.4 ms per deletion; up to **739× faster** than checkpoint replay on Gated DeltaNet 1.3B.
- Code: https://github.com/yihao-qiao/Unwrite · Project page: https://yihao-qiao.github.io/Unwrite

## Relevance to Our Domain

As linear/hybrid attention models (Gated DeltaNet, Mamba-style stacks) become the default for long-context serving, this paper supplies the missing privacy primitive they lack: softmax attention gets record deletion "for free" by dropping KV entries, but recurrent state has no such handle. For teams deploying assistants that ingest untrusted user input on memory-constrained hardware, Unwrite is a concrete, implementable control — and its shadow-state pattern generalizes to any "what would this state be without X?" question (auditability, counterfactual debugging). The low-rank delta storage also hints at a broader technique: tracking *differences between parallel runs* cheaply, rather than storing full states.

## Paper Metadata (verified 2026-12-03)

- **Canonical arXiv title**: "Unwrite: Deleting Records from Linear Attention Memory without Replay"
- **Authors**: Yihao Qiao, Sihao Hu
- **Subjects**: cs.LG; cs.CL · Submitted 2 Dec 2026 (v1)
- **Artifacts**: code https://github.com/yihao-qiao/Unwrite · project page https://yihao-qiao.github.io/Unwrite

## References

- Paper: https://arxiv.org/abs/2612.04321
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.04321
