---
title: Post-quantum migration of a deployed quantum-computing web platform — measured
  case study
diataxis: Explanation
domain: cloud-native
topic: cloud-security
source: arXiv
source_url: https://arxiv.org/abs/2612.41225
date: 2026-12-28
keywords:
- knowledge-base
- cloud-security
- cloud-native
- explanations
---
# Post-quantum migration of a deployed quantum-computing web platform

## Overview

This case study documents a partial, measured post-quantum migration of a small web platform used for quantum-computing workloads. Its main value is the separation between three different claims: a server can offer a hybrid TLS suite, a particular client connection actually negotiated it, and a server attestation proves that a computation was correct. The paper reports repairs and measurements rather than claiming a complete migration.

## Problem Statement

The audit found that stored API keys were protected by a key derivable from a public JWT header, and that result certificates could be forged. In addition, the platform's own outbound edge-runtime connection used classical X25519 even when dependent servers supported X25519MLKEM768. A migration therefore requires both cryptographic repairs and an inventory of real connection paths.

## Key Contribution

- Replaces the key-storage scheme with AES-256-GCM, a vault-held master key, and per-user HKDF subkeys.
- Uses ML-DSA-65 attestations over facts read by the server, verifiable through FIPS 204 implementations.
- Distinguishes remote capability probes from completed TLS handshakes and from outbound client configuration.
- Reports JavaScript attestation verification and signing costs, with code and measured data released as ancillary files.

## Technical Approach

1. Audit key storage and certificate trust boundaries.
2. Repair secret encryption and replace forgeable certificates with ML-DSA-65 attestations.
3. Exercise the attestation path with synthetic records through production code.
4. Probe dependent endpoints and completed TLS 1.3 handshakes separately.
5. Inspect the platform's outbound edge runtime and benchmark attestation operations.

## Results and Limits

- One-message probes found all six dependent endpoints selecting X25519MLKEM768; 11 of 12 completed TLS 1.3 handshakes used it, with one token service excepted.
- The open-source edge runtime negotiated only X25519 on the platform's outbound path.
- Pure-JavaScript verification took a median of 2.5–5.4 ms in three laptop runs, 1.1–1.6 times Ed25519; signing took 8–13 times as long and occurred once per result.
- No signed proof had yet been observed from a live hardware job. An attestation authenticates what the server recorded, not the correctness of the quantum computation.
- A negative probe could conflate an endpoint without hybrid support with one that declined TLS 1.3.

## Relevance to Our Domain

The note provides concrete migration evidence for cloud and post-quantum security work: inventory actual connections, repair trust boundaries, and avoid treating an attestation or capability probe as proof of end-to-end correctness.

## References

- Paper: https://arxiv.org/abs/2612.41225
- PDF: https://arxiv.org/pdf/2612.41225
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.41225
