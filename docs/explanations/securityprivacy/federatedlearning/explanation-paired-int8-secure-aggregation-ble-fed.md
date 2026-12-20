---
title: "Paired int8 Secure Aggregation for Blockchain-Auditable BLE Federated Learning"
diataxis: Reference
domain: Security & Privacy
topic: Federated Learning
source: "arXiv"
source_url: "https://arxiv.org/abs/2612.28331"
arxiv_id: "2612.28331"
date: 2026-12-20
keywords:
- knowledge-base
- Federated Learning
- Security & Privacy
- reference
- secure aggregation
- quantization
- BLE
- edge AI
- blockchain audit
visibility: public
---

# Paired int8 Secure Aggregation for BLE Federated Learning

## Overview
This paper proposes **PIB-Fed** (Paired int8 Implementation for BLE-Fed), a fixed-point re-encoding of the BLE-Fed secure-aggregation protocol (Mishra et al., ASIACRYPT 2025) designed for Internet-of-Things federated learning. The core idea: let edge clients aggregate their **int8-quantized** model updates entirely in the integer domain using a *pairing* of quantized values with mask shares, avoiding any return to floating point in the aggregation loop.

## Problem Statement
BLE-Fed's secure aggregation is **probabilistically correct**: its correctness relies on an *alignment probability* — the probability that mask and quantization error stay within a tolerance δ. For 16-bit fixed-point clients this probability is high (0.961), but it **collapses to 0.458 at 8-bit precision**, and the protocol offers no certificate to detect a corrupted result. Meanwhile, mainstream FL systems already train at int8 or lower, creating a precision mismatch between training and aggregation.

## Key Contribution
- Re-encodes BLE-Fed's mask-share arithmetic into a **paired int8 representation**, aligning secure aggregation with the int8 quantization already used at the edge.
- **Formal correctness certificate**: introduces an interval-inclusion criterion, checked by a smart contract on a public audit chain (deployed on **Sepolia testnet**), that verifies each aggregation result — replacing silent corruption with provable detection.
- Proves the paired encoding's quantization error is **O(2⁻⁸) and input-independent**.
- Establishes a **bit-width ceiling**: below 8 bits the protocol is **unconditionally infeasible**, independent of implementation.

## Technical Specification

| Parameter | BLE-Fed (baseline) | PIB-Fed |
|---|---|---|
| Client precision | 16-bit fixed | 8-bit int |
| Alignment probability | 0.961 | 0.967 |
| Correctness assurance | probabilistic only | probabilistic + on-chain certificate |
| Aggregation domain | fixed-point w/ float fallback | pure integer loop |
| Audit chain | none | Sepolia testnet |

Evaluation across **four datasets**, two architectures (**CNN**, **LSTM**), and two partition regimes (**IID and Dirichlet-based non-IID**) shows comparable accuracy and convergence versus 16-bit BLE-Fed, with a measured end-side speedup at 8-bit.

## Relevance to Our Domain
- **Federated learning security**: demonstrates how to close the classic gap between privacy-preserving aggregation (designed for high precision) and the low-precision reality of edge deployment.
- **Verifiable AI systems**: the interval-inclusion certificate is a transferable pattern — pair a cheap mathematical validity check with an audit chain instead of trusting silent-correct protocols.
- **Edge/IoT infrastructure**: quantifies concrete feasibility limits (the 8-bit floor) for secure aggregation on constrained BLE-class devices.

## References
- Paper: https://arxiv.org/abs/2612.28331
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.28331 (verified 2026-12-20, citationCount 0 — 3 days post-submission)
- Baseline: Mishra et al., BLE-Fed, ASIACRYPT 2025
