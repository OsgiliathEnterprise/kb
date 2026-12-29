---
title: An AES Based Secured Off-Chain Storage Layer for Three Tier IoT Framework
diataxis: Explanation
domain: security-privacy
topic: iot-firmware-security
source: arXiv (2612.41093)
source_url: https://arxiv.org/abs/2612.41093
date: 2026-12-24
keywords:
- knowledge-base
- iot-firmware-security
- security-privacy
- explanations
---
# An AES Based Secured Off-Chain Storage Layer for Three Tier IoT Framework

## Overview

This paper adds encryption to the off-chain payload-storage tier of a three-tier IoT-blockchain architecture. The goal is to reduce confidentiality exposure of sensor payloads while retaining the existing consensus and commitment layers.

## Problem Statement

In the described architecture, constrained sensing devices form Tier 1, gateways and validators using PBFT consensus form Tier 2, and off-chain storage forms Tier 3. SHA-256 commitments can support integrity checks, but plaintext payloads at Tier 3 remain vulnerable to confidentiality breaches.

## Key Contribution

- Proposes AES encryption for Tier 3 off-chain payloads.
- Supports AES-128 and AES-256 in CTR or GCM modes.
- Manages AES keys through the device's existing public-key infrastructure.
- Evaluates cryptographic overhead through simulations across algorithms, network sizes, and payload sizes.

## Technical Approach

The simulation methodology builds on ns-3 and Contiki-NG/Cooja. Encrypted payloads are stored off chain, while transaction commitments remain in the existing structure. The paper presents this as the confidentiality part of a security triad alongside integrity and authenticity.

## Results

- AES-128 overhead is reported as approximately 1.7–2.2% for typical IoT payloads.
- AES-256 overhead is reported as approximately 2.0–2.5% for typical IoT payloads.
- The authors consider these overheads acceptable for Class 1 and Class 2 constrained devices and report limited storage growth.
- These are simulation-based findings, not a live-deployment benchmark.

## Relevance to Our Domain

The note provides concrete cryptographic parameters and overhead ranges for IoT storage design. It is useful as a reference when assessing whether encryption can be added to an off-chain layer without dominating constrained-device resources, while keeping the simulation scope explicit.

## References

- Paper: https://arxiv.org/abs/2612.41093
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.41093?fields=title,citationCount,year
