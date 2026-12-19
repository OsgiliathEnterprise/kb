---
title: 'Post-Quantum Cryptography in Data Centres: Fat-tree and Jellyfish Case Studies'
diataxis: Explanation
domain: security-privacy
topic: quantum-cryptography
source: 'arXiv: Post-Quantum Cryptography in Data Centres: Fat-tree and Jellyfish
  Case Studies (arXiv:2611.41023)'
source_url: https://arxiv.org/abs/2611.41023
date: 2026-11-30
keywords:
- knowledge-base
- quantum-cryptography
- security-privacy
- explanations
---
# Post-Quantum Cryptography in Data Centres: Fat-tree and Jellyfish Case Studies

*Ignazio Pedone, Stefano Pirandola. arXiv:2611.41023 (cs.CR; cs.ET; cs.NI; cs.PF; quant-ph), submitted 2026-11-30. 22 pages, 7 figures.*

## Overview
Migrating security protocols to post-quantum cryptography increases the processing and bandwidth cost of establishing secure connections — but almost all prior measurements stop at single operations or single endpoint pairs. This paper benchmarks **post-quantum TLS 1.3 handshake traffic at network scale**, on two contrasting data-centre topologies (hierarchical fat-tree vs random-regular Jellyfish), to answer the question that actually matters for operators: how do PQC handshake costs affect a network where many connections share processing and link capacity?

## Problem Statement
Individual-operation benchmarks (keygen time, signature size) cannot predict network-level impact. When thousands of TLS handshakes with large PQC key material run concurrently, they contend for shared switch capacity and links — effects invisible to endpoint-only measurements. The paper asks: given real PQC traffic profiles, how much demand can a data-centre fabric actually serve, and does the topology or routing policy change the answer?

## Key Contribution
- A network-scale benchmark of **post-quantum TLS 1.3 handshakes** using NIST-standardised **ML-KEM** (KEM) and **ML-DSA** (signatures), with **Classic McEliece** as a modelled stress case for transmitting very large public keys during the handshake.
- Two contrasting topologies: hierarchical **fat-tree** (structured, predictable) vs **Jellyfish** (random regular, high bisection bandwidth), each evaluated under **independent shortest-path** and **coordinated fractional routing**.
- Finding 1: more demanding cryptographic profiles achieve **lower demand coverage and lower routing efficiency**, with substantial unserved demand persisting even where *average* link utilisation looks low — average-utilisation monitoring can mask PQC-induced congestion.
- Finding 2: coordinated (fractional) routing yields larger, more sustained coverage gains on Jellyfish than on fat-tree, indicating the combination of Jellyfish topology + fractional routing mitigates the network impact of demanding PQC profiles.

## Technical Approach
The methodology is a traffic-engineering study rather than a protocol change: model realistic PQC handshake flows (sized from ML-KEM/ML-DSA/Classic McEliece key and signature sizes), inject them into simulated fat-tree and Jellyfish fabrics at increasing load, and measure demand coverage (fraction of connection demand actually served), network stress, and routing efficiency under each routing policy. The contrast between the two topologies isolates the effect of structure vs randomness in fabric design, while the routing-policy contrast isolates the value of coordination beyond per-flow shortest path.

## Results
- Demand coverage degrades with cryptographic profile weight; Classic McEliece's large public keys are the worst case.
- Average link utilisation is a misleading health metric under PQC load — unserved demand coexists with low average utilisation.
- Jellyfish + fractional routing delivers the largest coverage gains, outperforming fat-tree under the same routing policies.

## Relevance to Our Domain
This connects our quantum-cryptography coverage (crypto choice) to cloud-infrastructure operations (fabric design): PQC migration is not only a library swap but a *network-capacity* event. For data-centre operators planning PQC rollout, the actionable takeaways are (1) size handshake traffic with real NIST profile sizes, not classical ones; (2) don't rely on average link utilisation to detect PQC-induced congestion; and (3) consider whether fabric topology/routing policy is part of the PQC migration plan. It complements our notes on PQ-safe cryptanalysis by covering the other side — deployment cost rather than breakage risk.

## References
- Paper: https://arxiv.org/abs/2611.41023
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.41023
- Related KB notes: [PQ-SAFE: Anthropic lattice cryptanalysis](explanation-pq-safe-anthropic-lattice-cryptanalysis.md), [QMA/QCMA oracle separation](explanation-qma-qcma-oracle-separation-quantum-cryptography.md)
