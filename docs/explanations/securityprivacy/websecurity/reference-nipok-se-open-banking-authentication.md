---
title: A Privacy-Preserving Framework using Non-Interactive Proofs of Knowledge for
  End-to-End Secure Authentication in Open Banking
diataxis: Explanation
domain: security-privacy
topic: web-security
source: 'arXiv: A Privacy-Preserving Framework using Non-Interactive Proofs of Knowledge
  for End-to-End Secure Authentication in Open Banking (arXiv:2612.41413)'
source_url: https://arxiv.org/abs/2612.41413
date: 2026-12-27
keywords:
- knowledge-base
- web-security
- security-privacy
- explanations
---
# A Privacy-Preserving Framework using Non-Interactive Proofs of Knowledge for End-to-End Secure Authentication in Open Banking

## Overview
NIPoK-SE replaces password-like bearer credentials in an Open Banking authentication flow with a Schnorr non-interactive proof of knowledge. The bank retains only a public key, while the user's long-term secret remains in a sealed software wallet. A Security Envelope integrates the proof into OAuth 2.0 and binds it to transaction-specific context.

## Protocol and Design Reference
- **Core proof**: a Schnorr non-interactive proof of knowledge over edwards25519.
- **Server state**: only the public key is stored; under the discrete-logarithm assumption in the random-oracle model, a credential-database leak alone does not provide impersonation capability.
- **Wallet**: the witness remains inside a sealed software wallet using authenticated encryption and an off-heap key. The client device is assumed uncompromised.
- **Freshness and binding**: the Fiat–Shamir challenge binds each proof to a one-time nonce, the server's TLS endpoint, and both identities.
- **OAuth integration**: the Security Envelope uses pushed authorization requests, proof keys for code exchange, signed responses, and certificate-bound tokens.

## Formal Assurance
The paper reports three assurance layers:
- the Σ-protocol core is machine-checked in **EasyCrypt**;
- the composed authentication step is bounded in **CryptoVerif**;
- all seven end-to-end **ProVerif** queries hold.

The formal models omit the prover identifier, which is an explicit scope limitation to retain when interpreting the assurance claims.

## Performance Reference
- Verification on one workstation: **67.2 μs**, within **5%** of an Ed25519 check.
- Payload: **96 bytes**, approximately **35× smaller** than the compared post-quantum baseline.
- Testbed over six replicate blocks: **83–87 journeys/s** at the limit, comparable to application-layer signature baselines.
- Relative to password login: **1.2–4.6×**, depending on Argon2id parameters.
- Median 99th-percentile latency below **120 ms** across the 30–60% operating band; no emulated wide-area delay was used.

## Relevance to Our Domain
This note is a protocol and evaluation reference for authentication systems that need to avoid reusable bearer secrets. It also illustrates the importance of separating cryptographic verification cost from the complete login journey: Argon2id configuration and end-to-end flow design materially affect the measured result.

## References
- Paper: https://arxiv.org/abs/2612.41413
- Code and data: https://doi.org/10.5281/zenodo.24525751
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.41413 (citationCount=0 at check time)
