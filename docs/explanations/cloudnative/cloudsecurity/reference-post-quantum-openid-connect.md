---
title: 'Post-Quantum OpenID Connect: Measuring the Performance Overhead of ML-DSA
  Token Signatures and Hybrid TLS in Authorization Code Flows'
diataxis: Explanation
domain: cloud-native
topic: cloud-security
source: arXiv (2612.40065)
source_url: https://arxiv.org/abs/2612.40065
date: 2026-12-27
keywords:
- knowledge-base
- cloud-security
- cloud-native
- explanations
---
# Post-Quantum OpenID Connect: Measuring the Performance Overhead of ML-DSA Token Signatures and Hybrid TLS in Authorization Code Flows

## Overview

This paper measures what a post-quantum migration costs in an OpenID Connect authorization-code flow. It compares seven configurations on five machines at three layers: JWS token signatures, TLS 1.3 handshakes, and complete logins. The main finding is that token and certificate size can matter as much as, or more than, cryptographic computation.

## Problem Statement

Post-quantum migration discussions often focus on interoperability and crypto agility, while quantitative performance data are scarce. A migration can affect signing, verification, handshake CPU, message sizes, TCP behavior, browser cookie limits, and wide-area latency. A useful evaluation must therefore cover both local measurements and network-level consequences.

## Key Contribution

- A benchmark harness and raw results for JWS, TLS, and end-to-end OpenID Connect experiments.
- Seven configurations ranging from classical RS256/ES256 and X25519 to hybrid and full post-quantum combinations using ML-DSA and X25519MLKEM768.
- Measurements on five machines with a pinned toolchain, plus a wide-area latency model for large certificate chains.
- A warning that platform-specific OpenSSL builds can distort post-quantum benchmark results by up to an order of magnitude.

## Technical Approach

The experiments separate primitive signing and verification, full TLS handshakes, and complete authorization-code logins with private-key JWT client authentication. The paper reports medians and compares cold and pooled back-channel connections. Its WAN model accounts for certificate-chain size, TCP initial-window behavior, serialization, and CPU time; it is a model rather than a guarantee for every network.

## Reference Measurements

- Hybrid key agreement adds about **2.3 KB** and **43-267 microseconds of CPU per handshake** (**17-31%** in the reported settings).
- ML-DSA-44 ID tokens are **5.9 times larger** than ES256 tokens; signing is **15-23 times slower**, while verification is only **1.25-1.74 times slower**.
- Full post-quantum ML-DSA-44 adds **1.5-9.3 ms** to an end-to-end login over ES256 (**40-91%**) and **0.4-5.0 ms** over RS256.
- ML-DSA-65 and ML-DSA-87 certificate chains can exceed the typical TCP initial congestion window and add a round trip, modeled at about **150 ms** per login on a 60 ms mobile link.
- ML-DSA-65 ID tokens also exceed the **4,096-byte** cookie size that browsers must support.

## Relevance to Our Domain

This reference is useful for cloud identity and security architecture: post-quantum migration requires planning for message size, connection behavior, and browser limits, not just algorithm substitution. The released harness makes it possible to reproduce the measurements on a controlled toolchain.

## References

- Paper: https://arxiv.org/abs/2612.40065
- Benchmark harness and raw results: https://github.com/fujie/oidc-pqc-bench
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.40065
- Full text: https://arxiv.org/html/2612.40065
