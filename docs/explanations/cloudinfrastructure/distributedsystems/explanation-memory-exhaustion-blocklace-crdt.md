---
title: Memory-Exhaustion Attack on the Blocklace Byzantine-Repelling CRDT
diataxis: Explanation
domain: cloud-infrastructure
topic: distributed-systems
source: arXiv
source_url: https://arxiv.org/abs/2607.15185
date: 2026-07-16
keywords:
- knowledge-base
- distributed-systems
- cloud-infrastructure
- explanations
---
# Memory-Exhaustion Attack on the Blocklace Byzantine-Repelling CRDT

## Overview

This paper presents a security analysis of the Blocklace data structure, a Byzantine-fault-tolerant Conflict-Free Replicated Data Type (CRDT). The Blocklace is a directed acyclic graph that encodes causal relationships between authenticated updates in a distributed system, with restrictions designed to limit the replication of arbitrary updates even in the presence of colluding Byzantine nodes. The paper demonstrates that despite these restrictions, the "finite" number of replicated updates can be made arbitrarily large — up to the size of the identifier space used for message authentication — effectively enabling memory-exhaustion attacks against correct nodes.

## Problem Statement

The Blocklace CRDT was designed to solve a specific problem in distributed systems: limiting the replication of arbitrary updates in the presence of Byzantine (malicious) nodes. Its replication rules state that a new update is replicated only if:

1. It reveals a new Byzantine node, OR
2. It was signed by a seemingly correct node AND provides evidence incriminating known Byzantine nodes

The design claims that only a finite number of arbitrary updates will be replicated by correct nodes, even with colluders that never produce incriminating evidence. This paper shows that claim is incorrect in practice.

## Key Contribution

- **Attack demonstration**: Proof that the finite replication bound can be made arbitrarily large, up to the full identifier space
- **Practical impact**: Malicious nodes can overwhelm correct nodes with arbitrary, useless updates
- **Mitigation recommendation**: Practical deployments need additional restrictions on accepted identifiers beyond the Blocklace's built-in protections
- **Design flaw identification**: The replication behavior's theoretical guarantees don't hold against coordinated identifier-space exhaustion

## Technical Approach

The Blocklace uses a DAG structure where:

- Each node produces authenticated updates
- Causal relationships between updates are encoded in the graph structure
- Replication is conditional on Byzantine detection or evidence provision

The attack exploits the fact that the "finite" bound on replicated updates scales with the identifier space size. If the identifier space is large (e.g., cryptographic hashes), the effective bound is so large that it enables denial-of-service through memory exhaustion.

## Results

- The finite replication guarantee holds only in the theoretical sense — the bound is the size of the identifier space
- For practical identifier spaces (e.g., 256-bit hashes), the bound is effectively unbounded
- Correct nodes can be overwhelmed with useless updates, consuming memory and processing resources
- The paper recommends additional identifier acceptance restrictions for practical deployments

## Relevance to Our Domain

This paper is relevant to distributed systems design and cloud infrastructure security. CRDTs are widely used in distributed databases, collaborative editing systems, and edge computing architectures. Understanding the security limitations of Byzantine-tolerant CRDTs is essential for systems that operate in untrusted environments. The finding that theoretical bounds can be practically meaningless highlights the importance of considering concrete identifier space sizes when designing fault-tolerant systems.

## References

- Paper: https://arxiv.org/abs/2607.15185
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2607.15185
