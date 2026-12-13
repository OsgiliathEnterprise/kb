---
title: 'Towards Post-Quantum Blockchain Migration: Benchmarking ML-DSA, FN-DSA, and
  SLH-DSA in Polkadot Substrate'
diataxis: Explanation
domain: security-privacy
topic: quantum-cryptography
source: 'arXiv: Towards Post-Quantum Blockchain Migration: Benchmarking ML-DSA, FN-DSA,
  and (arXiv:2612.13109)'
source_url: https://arxiv.org/abs/2612.13109
date: 2026-12-10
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

## References

- Paper: https://arxiv.org/abs/2612.13109 — Raman Singh, Hitesh Tewari; submitted 8 Dec 2026 (cs.CR)
- Related notes: `example-pqsb-quantum-safe-bitcoin-spends.md`, `explanation-ecc-n-over-3-security-margin-december-2026.md` (this topic)
