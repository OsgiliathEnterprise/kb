---
title: Formalizing the Chandy-Lamport Distributed Snapshot Reordering Theorem in ACL2
diataxis: Explanation
domain: system-design
topic: distributed-systems-foundations
source: 'arXiv: Formalizing the Chandy-Lamport Distributed Snapshot Reordering Theorem
  in ACL2 (arXiv:2612.05748)'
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

## Background: the algorithm being formalized
The Chandy–Lamport distributed snapshot algorithm (Chandy & Lamport, "Distributed Snapshots: Determining Global States of Distributed Systems", ACM TOPLAS 7(1), 1985) lets an asynchronous distributed system record a *consistent global snapshot* without halting computation: a process that initiates the snapshot records its own state and sends *marker* messages over each outgoing channel; a process records the state of an incoming channel as the sequence of messages received after it recorded its own state and before it receives the marker from the sender. Consistency of the recorded state vector then rests on the reordering argument this paper machine-checks.

## Publication Details
- Published in the Proceedings of the ACL2 Implementation Workshop (ACL2-2026), arXiv:2612.03645.
- Journal reference: EPTCS 459, 2026, pp. 104–121; related DOI: https://doi.org/10.4204/EPTCS.459.8
- Categories: cs.LO (primary), cs.DC. License: CC BY 4.0.

## References
- Paper: https://arxiv.org/abs/2612.05748
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.05748
- Authors: Mohammad Bin Monjil, Sandip Ray
