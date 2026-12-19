---
title: 'zk-Sable: Per-Client Zero-Knowledge Proofs of Batched, Bit-Exact LLM Inference
  with Open Weights'
diataxis: Explanation
domain: security-privacy
topic: model-provenance
source: 'arXiv: zk-Sable: Per-Client Zero-Knowledge Proofs of Batched, Bit-Exact LLM
  Inference (arXiv:2612.01392)'
source_url: https://arxiv.org/abs/2612.01392
date: 2026-12-02
keywords:
- knowledge-base
- model-provenance
- security-privacy
- explanations
---
# zk-Sable: Per-Client Zero-Knowledge Proofs of Batched, Bit-Exact LLM Inference with Open Weights

**Authors:** Tomer Solberg (cs.CR, cs.AI; submitted 2026-12-01)

## Overview

Sable can cryptographically prove that a committed, integer-quantized transformer produced a given reply from a given prompt — bit for bit. But its proofs are hundreds of MiB, are *not* zero-knowledge, and leak every other sequence in the batch. zk-Sable fixes all three: it converts one batch proof into **~0.8 MiB per-client zero-knowledge proofs**, each revealing only that client's own prompt/reply statement while hiding everyone else's data, the computation trace, and the main proof — with the model and its weights public.

## Problem Statement

- Batched inference is how production LLM serving actually works, but Sable-style batch proofs couple all clients: a verifier (or anyone holding the proof) sees every sequence in the batch.
- Proof size in the hundreds of MiB makes per-request verification impractical.
- Without zero-knowledge, "verifiable inference" leaks exactly the privacy property users would demand when they ask for verification.

## Key Contribution

- **Batch → per-client ZK reduction:** a single Sable proof of a batch is compiled into one small ZK proof per client; each client's statement is public to them, everything else stays hidden.
- **Three-layer recursion:** layer 1 proves the main verifier; layer 2 proves layer 1's verifier plus the batch statement; layer 3 proves layer 2's verifier in zero knowledge.
- **Security analysis:** the final layer is statistical ZK (honest-verifier; non-interactive in the programmable random-oracle model; computational as implemented with ChaCha20) and knowledge-sound in the random-oracle model. Round-by-round soundness error ≤ 2^-103.4 per hash evaluation; composition 2^-101.4 under an ideal-permutation model of Poseidon2 — conditional on the recorded circuits computing their verifiers (tested in the work) and on Fiat-Shamir preserving the per-layer bound.

## Technical Approach

The construction is a recursion over Sable's existing proof system rather than a new prover: each recursive layer compresses "the previous verifier was computed correctly" into a smaller statement, until only the client's own input/output relation remains public. One-time preparation per model and sequence shape amortizes the heavy lifting; after that, proving is incremental.

## Results (lookup)

| Setting | Numbers |
|---|---|
| Hardware (main experiments) | 1× RTX PRO 6000 |
| Models | Qwen2.5-32B, Qwen3-32B, Qwen3-30B-A3B |
| Workload | up to 4 sequences × 4,096 tokens, or 1 × 16,384; 16-token greedy replies |
| Main proof time | 99–713 s |
| Recursion overhead | median +17% to +32% after one-time prep per model/shape |
| Per-client verification | ~1 s |
| Scale-up (8 GPUs) | GLM-5.3-Flash (45 layers) at 4K and 16K tokens: 147–396 s main proof; warm recursion +186 to +316 s per batch |
| Accuracy cost of the proved integer function | WikiText-2 perplexity +1.9% to +8.3% vs BF16 (up to +9.9% on 16K-token PG-19 windows); MMLU −1.4 to −1.6 points |

## Relevance to Our Domain

zk-Sable sits at the intersection of verifiable inference and batch privacy — the two properties that keep ZK inference from shipping in multi-tenant serving. Combined with the FlashProve notes in this topic, it sketches a full stack: weight commitment (FlashProve) + per-client private verification (zk-Sable). The ~1 s verify time is the number that matters for production feasibility; the 17–32% recursion overhead and the perplexity/MMLU cost of integer-quantized proving are the honest trade-offs to carry into any architecture decision.

## References

- Paper: https://arxiv.org/abs/2612.01392 (submitted 2026-12-01, cs.CR/cs.AI)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.01392?fields=citationCount,year
- Related: [[explanation-flashprove-provable-inference]] — weight-commitment side of provable inference and its cost
- Related: [[reference-flashprove-next-verifiable-inference]] — production-API verifiable inference without native-serving changes
