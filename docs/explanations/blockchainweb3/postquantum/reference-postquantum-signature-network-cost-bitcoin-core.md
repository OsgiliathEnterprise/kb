---
title: Post-Quantum Signatures in Bitcoin Core — Measured Network Cost (HAWK-512 Case
  Study)
diataxis: Explanation
domain: blockchain-web3
topic: post-quantum
source: arXiv (2612.28210)
source_url: https://arxiv.org/abs/2612.28210
date: 2026-12-20
keywords:
- knowledge-base
- post-quantum
- blockchain-web3
- explanations
---
# Reference: Measured Network Cost of Post-Quantum Signatures in Bitcoin Core (HAWK-512)

## Overview
First measurement of post-quantum signature overhead on a **real, geographically distributed Bitcoin Core network**: the authors integrate HAWK-512 (a lattice-based scheme) into Bitcoin Core as a new witness output type and run it head-to-head with ECDSA on a private 1000-node network across 26 AWS regions with an empirically motivated topology (30-block runs per scheme). Useful as a numbers-on-the-table reference for any PQ migration discussion in blockchain networks.

## Measured Parameters (HAWK-512 vs ECDSA)

| Metric | HAWK-512 | ECDSA | Notes |
|---|---|---|---|
| Transactions per full block | **0.275×** | 1× | Weight accounting prediction holds |
| Full-block size | **2.10×** | 1× | Driven by signature/key sizes |
| Capacity at 10-min target | **3.3 tx/s** | 11.9 tx/s | ~72% capacity loss |
| Per-transaction connection time | 0.88× | 1× | Roughly similar; block connection time scales with tx count per block |
| Block propagation at equal fill | not comparable | — | ECDSA injection rate too low to fill blocks; too few blocks to decide |

**Largest measured cost: block capacity.** The paper reports HAWK as a *measured case, not a recommendation*.

## Caveats & Context
- **HAWK was withdrawn from NIST's Additional Digital Signatures process in July 2026** following a key-recovery attack (later reported as AI-discovered) — verified independently; treat this paper as a methodology/case-study contribution, not a scheme endorsement.
- Testbed: regtest validation first, then the 1000-node/26-region private network.
- The propagation question (do PQ blocks spread slower?) remains open in this testbed due to injection-rate and sample-size limits.

## Key Contribution
- End-to-end integration of a PQ scheme as a new Bitcoin Core witness output type, validated on regtest.
- The first large-scale, geographically distributed empirical comparison of PQ vs ECDSA block dynamics in Bitcoin Core.
- Demonstrates that the dominant cost is *weight/capacity*, not per-transaction connection latency — a planning-relevant asymmetry for chain designers.

## Relevance to Our Domain
Concrete planning numbers for post-quantum migration of transaction-ledger systems: if signature sizes grow ~4×, effective TPS at fixed block interval shrinks proportionally — governance and scaling decisions (block size, aggregation, threshold signatures) should budget for this. The generalizable method (fork Bitcoin Core with a new witness type, measure on a distributed topology) is a template for evaluating any PQ candidate.

## References
- Paper: https://arxiv.org/abs/2612.28210 (Vincent Cautaerts, Kevin Bogner, Varesh Mishra, Tom Van Cutsem, Bart Preneel — 10 pages, 5 figures, 2 tables, submitted 2026-12-17 v1, cs.CR, DOI: 10.48550/arXiv.2612.28210)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.28210
- Context: NIST Additional Signatures process; HAWK withdrawal coverage (July 2026)
- Verified against arXiv abstract, 2026-12-20 (KB Zookeeper enrichment)
