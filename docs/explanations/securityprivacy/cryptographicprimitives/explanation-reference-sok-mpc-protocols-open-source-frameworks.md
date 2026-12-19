---
title: 'SoK: Bridging Secure Multi-Party Computation Protocols and Open-Source Frameworks'
diataxis: Explanation
domain: security-privacy
topic: cryptographic-primitives
source: 'arXiv: SoK: Bridging Secure Multi-Party Computation Protocols and Open-Source
  Frameworks (arXiv:2612.01541)'
source_url: https://arxiv.org/abs/2612.01541
date: 2026-12-03
keywords:
- knowledge-base
- cryptographic-primitives
- security-privacy
- explanations
---
# SoK: Bridging Secure Multi-Party Computation Protocols and Open-Source Frameworks

## Overview
A Systematization of Knowledge (SoK) on the gap between secure multi-party computation (MPC) protocol research and the open-source frameworks that actually implement it. The paper systematizes modern general-purpose MPC protocols, maps them to 33 maintained open-source frameworks, benchmarks 21 protocols in a single codebase plus 9 frameworks under one harness, and traces how (and why) protocols do or don't reach maintained codebases.

## Why the Bridge Is Broken
The authors identify four recurring problems:
- Protocol families are described under **incompatible assumptions** across papers, making cross-paper comparison unreliable.
- Frameworks often implement only part of what a paper describes, or depend on **trusted-dealer setups** that are easy to overlook when adopting a framework.
- Published performance numbers are rarely comparable (different workloads, networks, configurations).
- New protocols rarely make it into maintained codebases at all.

## What the SoK Systematizes
The scope is general-purpose MPC built from three primitives: **secret sharing, oblivious transfer (OT), and garbled circuits**. Protocol families are organized along explicit criteria:

| Criterion | Examples covered |
|-----------|-----------------|
| Corruption threshold | honest-majority vs. dishonest-majority |
| Adversary model | semi-honest vs. malicious |
| Algebraic domain | prime-field, replicated, function sharing |
| Preprocessing source | OT-based (e.g., TinyOT-style), dealer-assisted |
| Online cost profile | per-operation communication/computation |

Families covered include honest-majority Shamir and replicated secret sharing, the SPDZ family with Boolean protocols built on OT extensions, 2-party and multi-party garbled circuits, and dealer-assisted function secret sharing.

## Framework Mapping
- **33 open-source frameworks** are mapped to the protocol families they implement.
- Every mapping entry is validated against source code and documentation.
- The map explicitly separates **implemented guarantees from claimed ones** — a key distinction when selecting a framework for a deployment with real security requirements.

## Benchmark Findings (single harness, emulated LAN/WAN)
21 protocols were reimplemented in one codebase, and 9 frameworks were evaluated under a single harness on the same protocol classes:

- **Malicious-security overhead** is 2.7–12× over semi-honest for honest-majority secret sharing, but jumps to **34–112×** for dishonest-majority protocols — the security level choice dominates cost more than the specific protocol within a class.
- **Implementation and configuration differences alone cause up to 16× variation** inside a single protocol class, so published numbers from different codebases cannot be compared directly.
- The audit found **correctness defects in three frameworks**, underscoring that "implements protocol X" claims need verification.

## Open Problems
The SoK closes with a prioritized list of open problems for the research–framework pipeline: standardizing assumption descriptions, making trusted-dealer dependencies explicit in framework documentation, and building maintained implementations for newer protocol families.

## Relevance to Our Domain
For teams evaluating MPC for cloud security use cases (private set intersection, secure aggregation, confidential joint computation), this SoK is a practical selection guide: it tells you which guarantees a framework actually provides, what the real cost of malicious security is in your threat model, and why two benchmarks of "the same protocol" can differ by an order of magnitude.

## References
- Paper: https://arxiv.org/abs/2612.01541 (v1, submitted 2026-12-01; 17 pp., 3 figures; cs.CR; CC-BY-4.0)
- Authors: Fuyi Wang, Yaxi Yang, Junzhe Dong, Chao Chen, Leo Yu Zhang, Ming Ding, Kok-Leong Ong, Jianying Zhou
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.01541

## Status (verified 2026-12-03)
Paper confirmed on arXiv as v1 (submitted 2026-12-01). All quantitative claims in this note — 33 mapped frameworks, 21 protocols benchmarked in one codebase plus 9 external frameworks, malicious-security overhead of 2.7–12× (honest-majority) vs 34–112× (dishonest-majority), up to 16× within-class implementation variance, and correctness defects in three frameworks — match the published abstract exactly. Released under CC-BY-4.0; no separate code repository is linked from arXiv as of this date.
