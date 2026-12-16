---
title: 'Towards Post-Quantum Blockchain Migration: Benchmarking ML-DSA, FN-DSA, and
  SLH-DSA in Polkadot Substrate'
diataxis: Explanation
domain: security-privacy
topic: quantum-cryptography
source: 'arXiv: Towards Post-Quantum Blockchain Migration: Benchmarking ML-DSA, FN-DSA,
  and (arXiv:2612.13109)'
source_url: https://arxiv.org/abs/2612.13109
date: 2026-12-16
keywords:
- knowledge-base
- quantum-cryptography
- security-privacy
- explanations
---
# Towards Post-Quantum Blockchain Migration: Benchmarking ML-DSA, FN-DSA, and SLH-DSA in Polkadot Substrate

## Overview

Blockchains sign and validate every transaction with classical signature schemes, leaving them exposed to future quantum attacks. This paper integrates **all variants of the NIST-approved post-quantum digital signature algorithms — ML-DSA, FN-DSA, and SLH-DSA — into a real blockchain framework (Polkadot Substrate)** and benchmarks transaction performance, producing a concrete migration data-point: which PQ variant performs best at each NIST security category under both instant-seal and real consensus.

## Problem Statement

PQ migration for blockchains is not just "swap the signature scheme": signatures sit on the hot path of every transaction (signing, gossip, validation, block storage), so key/signature size and verification cost directly hit throughput and latency. Benchmarks on generic crypto libraries don't capture blockchain integration costs; benchmarks inside an actual chain framework do.

## Integration Reference (what was modified)

| Component | Change |
|---|---|
| **Polkadot-SDK** | PQ signature variants integrated |
| **Solochain template** | PQ signature variants integrated |
| **Subxt library** | modified to include signers based on **all variants** of ML-DSA, FN-DSA, SLH-DSA |
| **Load generator** | custom Subxt client submitting a **burst of 1000 transactions** to the running modified Solochain |
| **Node modes measured** | **instant-seal** and **standard consensus mechanism** |

## Benchmark Results (best variant per NIST security category)

| NIST security category | Best-performing variant |
|---|---|
| Category 1 (~128-bit) | **FN-DSA-512** |
| Category 3 (~192-bit) | **ML-DSA-65** |
| Category 5 (~256-bit) | **FN-DSA-1024** |

(FN-DSA = Falcon-family scheme; ML-DSA = CRYSTALS-Dilithium; SLH-DSA = SPHINCS+ hash-based fallback.)

## Relevance to Our Domain

The headline planning fact for any post-quantum roadmap: **category-1 and category-5 prefer a different algorithm family than category-3** — i.e., the optimal PQ signature choice is security-level-dependent, so a chain (or any high-volume transaction-signing infrastructure) cannot pick one variant once and scale it across assurance tiers. The instant-seal vs consensus split also shows how much of the PQ overhead is signature work versus block-finality work — the same question we face when estimating PQ overhead for CI artifact signing and mTLS estates.

## Concrete Numbers (enriched 2026-12-16, from paper Tables II & IV)

Setup: local Solochain node (Ubuntu 22.04.5, i5-13400 10-core, 20 GB RAM), burst of 1000 txns; FN-DSA via `falcon-rs` 0.2.4 (constant-time variant, side-channel mitigation), SLH-DSA via `purecrypto` 0.6.29; deterministic keygen; consensus mode = Aura PoA, 6 s blocks; cross-variant ranking via **TOPSIS**.

| Metric (1000-tx burst) | SR25519 (classical) | FN-DSA-512 | ML-DSA-65 | FN-DSA-1024 | SLH Shake-192s (worst) |
|---|---|---|---|---|---|
| Extrinsic size (bytes) | 148 | 1,790 | 5,341 | 3,454 | 16,354 |
| Signing latency (ms) | 0.013 | 0.226 | 0.527 | 0.451 | 693 |
| Workload completion (s) | 90 | 84 | 96 | 96 | 918 |
| Blocks consumed | 16 | 15 | 17 | 17 | 154 |
| Total KiB consumed | 145 | 1,748 | 5,220 | 3,373 | 15,999 |

- Key insight: **latency/throughput of ML-DSA & FN-DSA ≈ classical**; the real PQ tax is **block storage** — average block size 9.1 KiB (classical) vs up to 2,220 KiB (SLH SHA2-256f); SLH "s" variants additionally crush throughput (7.5–14.9 tx/block vs 63.5).
- Paper's overall verdict: **FN-DSA-1024 is the winner** — highest NIST category with performance comparable to the best lower-category variants.
- Cross-check: a companion IEEE APAN 2026 study (doi:10.1109/apan70967.2026.11709608) on ML-DSA in Substrate found on-chain verification stays cheap (0.07–0.32 ms) but signing throughput collapses at high levels (ML-DSA-87: 23 ops/s vs ~1,000 classical) and txns-per-block drops ~50× (27k → 538).

## References

- Paper: https://arxiv.org/abs/2612.13109 — Raman Singh, Hitesh Tewari; submitted 8 Dec 2026 (cs.CR)
- Companion ML-DSA benchmark: https://doi.org/10.1109/apan70967.2026.11709608
- Press coverage: https://quantumzeitgeist.com/quantum-safe-transactions-polkadot-blockchain-node/
- Related notes: `example-pqsb-quantum-safe-bitcoin-spends.md`, `explanation-ecc-n-over-3-security-margin-december-2026.md` (this topic)
