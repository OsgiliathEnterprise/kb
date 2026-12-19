---
title: 'SPiDER: A Hop-by-Hop Secure and Privacy-Preserving DNS Extension'
diataxis: Explanation
domain: security-privacy
topic: dns-security
source: 'arXiv: SPiDER: A Hop-by-Hop Secure and Privacy-Preserving DNS Extension (arXiv:2612.03940)'
source_url: https://arxiv.org/abs/2612.03940
date: 2026-12-04
keywords:
- knowledge-base
- dns-security
- security-privacy
- explanations
---
# SPiDER: A Hop-by-Hop Secure and Privacy-Preserving DNS Extension

## Overview

Plain DNS resolves queries in plaintext over UDP port 53 — trivially eavesdroppable and tamperable. The standard mitigations each protect only part of the path: DoT/DoH/DoQ encrypt client-to-resolver traffic, DNSSEC authenticates DNS data, and RFC 9539 protects resolver-to-nameserver traffic *opportunistically*, without authentication. Full-DoH covers every hop but pays a TLS session plus certificate validation for **each** authoritative server, multiplying resolution time by 2.4–2.7×. Roy, Kulkarni and Das propose **SPiDER** (Secure and Private DNS with Encrypted Resolution): authenticated encryption on *every* hop — local resolver → recursive resolver → authoritative nameserver — without any per-hop TLS handshake.

## Problem Statement

The gap in the current DNS security stack is the middle of the path: after a client's query leaves the resolver, it travels to authoritative servers with at best unauthenticated opportunistic protection (RFC 9539). Closing that gap with full-DoH is possible but expensive — per-authoritative-server TLS handshakes and certificate validation add 2.4–2.7× to resolution time, which is why the ecosystem standardized on partial coverage instead.

## Key Contribution

- **Handshake-free, per-message asymmetric cryptography** for every hop: each SPiDER message is signed with **RSA-PSS** and encrypted with **RSA-OAEP**. No session state, no per-server certificate validation — authentication and confidentiality are carried in the message itself.
- **Fixed-size wire format**: every SPiDER message fits a fixed **516-byte ciphertext**, keeping it predictable for path-MTU and forwarding behavior.
- **Measured latency positioning**: SPiDER's RTT lies **between DoT and DoH** for SPiDER-agnostic domains, with higher RTT for SPiDER-compliant domains — i.e., full-path protection at a cost between the two existing endpoints of the spectrum.

## Technical Approach

Instead of negotiating a channel per hop (TLS), SPiDER makes each message self-contained: the sender signs and encrypts the query/response payload with the receiver's asymmetric key material, so every hop is independently authenticated and private. The design trades RSA's per-message CPU cost for the elimination of handshake round-trips and certificate chains — which is what actually dominates full-DoH's 2.4–2.7× penalty on the resolver→authoritative segment.

## Results

- Every hop (local → recursive → authoritative) carries authenticated, encrypted traffic with no per-hop handshake.
- RTT for SPiDER-agnostic domains sits between DoT and DoH; compliant domains pay a higher but bounded RTT.
- 516-byte fixed ciphertext per message.

## Relevance to Our Domain

The KB's DNS-security topic covers the trust-chain side (DNSSEC CDS/CDNSKEY consistency, dangling records). SPiDER completes the picture on the *confidentiality/authenticity-of-the-path* side: it makes explicit why single-hop encryption leaves resolver→authoritative traffic exposed, and quantifies the handshake cost that blocks the obvious fix. For teams evaluating DNS security posture beyond DoH/DoT adoption, the hop-by-hop framing — and the RSA-PSS/RSA-OAEP per-message design as an alternative to session-based TLS — is a useful reference point.

## References

- Paper: https://arxiv.org/abs/2612.03940
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.03940
- Related KB notes: `security-privacy/dns-security/` (DNSSEC CDS/CDNSKEY consistency, dangling DNS takeovers)
