---
title: 'vCheck: Formally Verified Checkpointing for LLM Training'
diataxis: Explanation
domain: ai-machine-learning
topic: ml-ops
source: 'arXiv: vCheck: Formally Verified Checkpointing for LLM Training (arXiv:2612.15803)'
source_url: https://arxiv.org/abs/2612.15803
date: 2026-12-11
keywords:
- knowledge-base
- ml-ops
- ai-machine-learning
- explanations
---
# vCheck: Formally Verified Checkpointing for LLM Training

## Overview
vCheck is presented as the **first formally verified checkpointer for LLM training**. Multi-week, thousands-of-accelerators training jobs depend on asynchronous checkpointing to survive routine failures; vCheck machine-proves (in Lean) that its asynchronous checkpoint/recover path restores exactly what a crash-free run would have produced.

## Problem Statement
Modern checkpointers overlap saving with training to avoid stalls — and that concurrency is where bugs hide. A corrupted checkpoint is worse than a crash: the job resumes *without any error* and silently trains on wrong weights. Bounded testing cannot cover every interleaving and crash point.

## Key Contribution
- Verifies the **efficient asynchronous design directly** rather than falling back to an easier synchronous design.
- Narrow **byte-level interface** isolates the checkpointer from the training stack, making the proof modular.
- Machine-checked Lean proof covers the **Go code that actually runs** — the proof obligation matches the deployed artifact.
- Guarantee: recovery returns a checkpoint such that resuming from it yields the same output as a crash-free run. The proof effort itself surfaced bugs extensive testing had missed.

## Results
- Four models up to 13B parameters.
- Checkpoints **every iteration** with dense-model training throughput within **2%** of a no-checkpoint run.
- Matches or outperforms three state-of-the-art (unverified) checkpointers. To be open-sourced.

## Relevance to Our Domain
Silent checkpoint corruption is a supply-chain-integrity risk for any org running long RL/pretraining jobs: vCheck sets the bar — verification of the async path (not the toy sync model) with near-zero overhead is practical today. Pair with the vault's fault-tolerance/checkpointing notes in `cloud-infrastructure/distributed-systems/`.

## Paper Metadata
- Authors: Qinyu Xu, Jinkun Geng, Weiyang Wang, Anirudh Sivaraman
- Submitted: 9 Dec 2026 (v1) — 14 pages, 12 figures, 4 tables
- Subjects: cs.DC (primary), cs.LG, cs.LO
- License: CC BY 4.0; HTML version available on arXiv

## How the Verification Works (from the abstract)
- vCheck verifies the **asynchronous design directly** — the one where bugs hide — rather than falling back to the easier-to-verify synchronous design.
- A **narrow byte-level interface** isolates the checkpointer from the training stack, making the proof modular.
- The machine-checked **Lean proof covers the Go code that actually runs** as part of the asynchronous checkpointer, so the proof obligation matches the deployed artifact.
- Guarantee: recovery returns a checkpoint such that resuming the crashed job from it yields the **same output as a crash-free run**; the proof effort itself uncovered bugs that extensive testing would have missed.
- Failure sources it must survive: link flaps, hardware faults, software crashes — routine in multi-week, thousands-of-accelerators jobs.

## References
- Paper: https://arxiv.org/abs/2612.15803
- Related in vault: `cloud-infrastructure/distributed-systems/` (checkpointing), `ai-machine-learning/ml-ops/`
