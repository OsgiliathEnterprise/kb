---
title: XBOM-based Cross-Layer Context Discovery for Cloud Continuum Security
diataxis: Explanation
domain: security-privacy
topic: supply-chain
source: 'arXiv: XBOM-based Cross-Layer Context Discovery for Cloud Continuum Security
  (arXiv:2612.05880)'
source_url: https://arxiv.org/abs/2612.05880
date: 2026-12-04
keywords:
- knowledge-base
- supply-chain
- security-privacy
- explanations
---
# XBOM-based Cross-Layer Context Discovery for Cloud Continuum Security

## Overview

Reference note on **XBOM-OpenC2**, an actuator profile that gives OpenC2 (the standard for commanding cyber-defense functions) a standardized way to *discover* the heterogeneous context those functions operate in. Published at the 2026 IEEE 17th International Conference on Cloud Computing (IEEE CLOUD). The mechanism: respond to an OpenC2 request with an eXtended Bill of Materials (XBOM) of the network, serialized as a fully compatible **CycloneDX** document — so any existing CycloneDX consumer can ingest cross-layer inventory (IoT devices through 5G and cloud layers) without new tooling.

## Problem Statement

Security orchestration across the cloud continuum needs a current, machine-processable view of resources and their dependencies. OpenC2 standardizes the *commands* sent to cyber-defense functions but defines no general mechanism for discovering the context in which those functions operate — every integration has to invent its own inventory exchange.

## Specification Summary

| Aspect | Detail |
|--------|--------|
| Profile name | XBOM-OpenC2 (actuator profile) |
| Output format | CycloneDX document (fully compatible), representing an eXtended BOM of the network |
| Architecture | Three-layer split: environment-specific collectors / format-independent orchestration / CycloneDX serialization |
| Validation | 120 passing unit tests; efficiency validated on emulated and virtualized scenarios |
| Scenario coverage | IoT devices, Linux hosts, 5G networks, Kubernetes, OpenStack |
| Publication | IEEE CLOUD 2026 (accepted version), 9 pages, 2 figures, 4 tables |

## Design Points

- **Collectors are pluggable per environment** (IoT, host, 5G, K8s, OpenStack) while the orchestration layer stays format-independent — new environments add a collector, not a new protocol.
- **Serialization is decoupled**: CycloneDX output is one concern, so other BOM formats could be produced from the same internal model (multi-format fidelity is an open item).
- The XBOM concept extends the classic software BOM to *cross-layer* network context: devices, hosts, and infrastructure layers with their dependencies, machine-processable end to end.

## Known Limitations (per authors)

- Scalability of discovery at larger fleet sizes.
- Cross-domain identity reconciliation (same asset seen by different collectors/layers).
- Freshness — how current the returned BOM is relative to live state.
- Multi-format fidelity when moving beyond CycloneDX.

## Relevance to Our Domain

This KB covers SBOM/BOM practice (SPDX vs. CycloneDX, Syft, Dependency-Track, SLSA provenance) and cloud-native security. XBOM-OpenC2 is a concrete instance of the BOM pattern applied to *security orchestration context discovery* rather than dependency management: if your OpenC2 deployment lacks a standardized way to answer "what are you looking at?", this profile is the reference implementation pattern — collectors/orchestrator/serializer split, CycloneDX as the lingua franca.

## References

- Paper: https://arxiv.org/abs/2612.05880
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.05880
- Authors: Daniele Canavese, Matteo Repetto
