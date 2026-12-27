---
title: 'uDDS: Universal Distributed Data Sealing for TEE'
diataxis: Explanation
domain: cloud-infrastructure
topic: distributed-systems
source: arXiv (2612.36196)
source_url: https://arxiv.org/abs/2612.36196
date: 2026-12-27
keywords:
- knowledge-base
- distributed-systems
- cloud-infrastructure
- explanations
---
# uDDS: Universal Distributed Data Sealing for TEE

## Overview

Trusted execution environments provide hardware-rooted confidentiality, but their native sealing mechanisms are platform-specific. Intel SGX, AWS Nitro Enclaves, and other TEEs have different APIs, libraries, and trust assumptions. uDDS proposes one distributed sealing interface for heterogeneous TEEs while keeping plaintext hidden from the sealing service operator. The evaluated prototype targets **AWS Nitro Enclaves**; SGX and TrustZone support is design-level and remains future work.

## Problem Statement

A developer may need to seal data for a cluster or multi-region deployment without writing separate platform-specific code or trusting the sealing service with plaintext. Native sealing can also tie data to a particular CPU or cloud key-management service, complicating portability and recovery.

## Key Contribution

- A unified sealing interface for heterogeneous TEEs (**Nitro prototype evaluated; SGX and TrustZone design-level**).
- **Blind decryption**, so the service can decrypt a blinded ciphertext without learning the plaintext.
- A Raft-based consensus layer that replicates cryptographic secrets only in TEE memory, providing crash fault tolerance and rollback resistance without persistent storage.
- Distributed monotonic counters for replay protection and cryptographic audit logs for operator accountability.

## Technical Approach

Clients blind their ciphertext with a random factor before submission. The cluster performs blind decryption under its private key, and the client removes the blinding factor to recover the plaintext. A master secret and derived keys protect the cluster; attestation and Raft consensus replicate secrets among TEE-protected nodes. The design separates crash fault tolerance from Byzantine fault tolerance, relying on the TEE threat model.

## Results

The reported evaluation uses a **9-node AWS Nitro Enclave deployment across 5 regions**. It reports **315 ms unsealing latency** with attestation and audit logging and **7.9-second cluster initialization**. The abstract claims tolerance of complete failure of any **2 regions**, but Section VII-C evaluates **leader failure** (2.9-second recovery), not a full two-region failure experiment. These measurements describe the prototype and deployment; they should not be read as a universal latency or fault-tolerance guarantee for other TEE platforms.

## Relevance to Our Domain

uDDS connects distributed-systems fault tolerance with confidential computing. It is relevant when designing multi-region or multi-vendor TEE services that need replay protection, auditability, and recovery without exposing sealed data to the operator. The architecture also illustrates why consensus, attestation, and cryptography must be evaluated together.

## Grounding note
Grounding correction — 2026-12-27: Table I distinguishes the evaluated Nitro prototype from design-level SGX and TrustZone support. Section VII-C evaluates leader failure (2.9-second recovery); the abstract's two-region tolerance claim is not presented there as a full two-region failure experiment.

## References

- Paper: https://arxiv.org/abs/2612.36196
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.36196 (citationCount reported as 0)
- Full text: https://arxiv.org/html/2612.36196
