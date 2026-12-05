---
title: Formalizing the Chandy-Lamport Distributed Snapshot Reordering Theorem in ACL2
diataxis: Explanation
domain: system-design
topic: distributed-systems-foundations
source: arXiv
source_url: https://arxiv.org/abs/2612.05748
date: 2026-12-03
keywords:
- knowledge-base
- distributed-systems-foundations
- system-design
- explanations
---
# Formalizing the Chandy-Lamport Distributed Snapshot Reordering Theorem in ACL2

## Overview
The correctness of the Chandy–Lamport global snapshot algorithm rests on a *reordering argument*: the recorded snapshot corresponds to some reachable global state because events can be permuted without changing that state. This work gives that argument its first machine-checked form, formalized and proved in ACL2.

## What the Formal Model Captures
- Process steps
- FIFO communication channels
- Checkpoint and marker behavior (the protocol's two mechanisms)
- The partition of events relative to the snapshot cut: **prerecording** vs **postrecording** events

## The Two Results
1. **Local swap property.** Whenever a postrecording event immediately precedes a prerecording event, the two can be exchanged without changing the relevant execution state. This is the atomic move of the argument.
2. **Global reordering theorem.** Repeated application of the local swap yields an *equivalent* execution in which all prerecording events occur before all postrecording events — and the reordered computation preserves both process-local states and channel contents. Hence the recorded snapshot is a consistent cut of some real execution.

## Why It Matters
The original 1970s-era argument was paper-only; its soundness depended on the reader trusting the "obvious" exchange step. A machine-checked version removes that gap: the swap property and the global theorem now hold in a logic where every inference is verified, which matters increasingly as snapshot-style algorithms feed into safety-critical state recovery, checkpointing, and verification of distributed protocols (including AI-generated protocol designs).

## Relevance to Our Domain
Reference material for anyone implementing or reasoning about distributed snapshots — state recovery, debugging, and live checkpointing in the systems covered by this topic. It also illustrates a pattern worth reusing: taking a classic correctness argument from the literature and closing its last mile with a proof assistant. Sits alongside the Steelhead (dual-mode consensus) and CheckCo (checkpoint-coordinated load balancing) notes in this topic.

## References
- Paper: https://arxiv.org/abs/2612.05748
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.05748
- Authors: Mohammad Bin Monjil, Sandip Ray
