---
title: 'BevoDB: Subsecond Private Information Retrieval on Multi-Terabyte Databases
  Without GPUs or Client Hints'
diataxis: Explanation
domain: cloud-infrastructure
topic: distributed-systems
source: arXiv (2612.27817)
source_url: https://arxiv.org/abs/2612.27817
date: 2026-12-20
keywords:
- knowledge-base
- distributed-systems
- cloud-infrastructure
- explanations
---
# BevoDB: Subsecond Private Information Retrieval on Multi-Terabyte Databases

## Overview
Private Information Retrieval lets a client fetch a record from a database without the operator learning *which* record. At multi-terabyte scale, prior PIR systems force a bad trade: heavy computation, heavy communication, client-side hints, GPU acceleration, or assumptions of non-colluding servers. **BevoDB** removes all four requirements, delivering sub-second private lookups on a 16 TB database using only commodity CPUs.

## Problem Statement
PIR cost scales with database size; single-server lattice PIR is communication-bound, while multi-server schemes rely on non-collusion and hint-based schemes shift state and trust assumptions to clients. There was no system achieving both low latency and low communication at the 10+ TB point on plain CPU clusters.

## Key Contribution
- **BevoPIR protocol** combining three techniques: bandwidth-efficient database scanning, ciphertext packing, and **logarithmic-depth folding** — keeping communication low without excessive cryptographic computation or noise growth in the underlying encryption.
- **Distributed folding architecture**: the database is sharded across CPU workers that fold intermediate results *locally* before encrypted aggregation, preserving query privacy across the entire database without non-collusion assumptions.
- Headline numbers: **952 ms end-to-end latency with 914 KB client–server communication** on a 16 TB database spread over 32 CPU servers, no client hints, no non-collusion, no GPUs.
- Practical application demonstrated: a browser privately checking whether a website's TLS certificate appears in a 256 GB public security log — **two lookups in under 120 ms**.

## Technical Approach
Rather than having the server (or servers) compute over the full encrypted scan, BevoPIR pushes a logarithmic-depth fold tree into the worker cluster: each worker reduces its shard locally, and only folded ciphertext aggregates travel up the tree, so client-facing traffic shrinks by orders of magnitude while per-worker cryptographic work stays within CPU budgets. Ciphertext packing amortizes homomorphic operations across many records per ciphertext.

## Results
Sub-second PIR at 16 TB / 32 CPU servers (952 ms, 914 KB); certificate-revocation-style checks against a 256 GB log in &lt;120 ms for two queries.

## Relevance to Our Domain
Distributed privacy infrastructure for our Cloud Infrastructure and Security & Privacy coverage: it makes previously impractical privacy patterns deployable — private certificate-transparency checks, privacy-preserving block explorer lookups (see our blockchain analytics notes), and confidential dataset APIs on standard CPU fleets, without new hardware or trust assumptions.

## References
- Paper: https://arxiv.org/abs/2612.27817 (Nitin Mathai; Talia Q. Chen; David J. Wu; Vijay Chidambaram)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.27817
- Related: [[reference-distributed-privacy-preserving-public-key-infrastructure]], [[reference-hedera-consensus-node-architecture]]
