---
title: Fast Paxos meets Erasure-Codes and Elastic Quorums
diataxis: Explanation
domain: cloud-infrastructure
topic: distributed-systems
source: 'arXiv: Fast Paxos meets Erasure-Codes and Elastic Quorums (arXiv:2612.12481)'
source_url: https://arxiv.org/abs/2612.12481
date: 2026-12-09
keywords:
- knowledge-base
- distributed-systems
- cloud-infrastructure
- explanations
---
# Fast Paxos meets Erasure-Codes and Elastic Quorums

## Overview

Fast-eAID is the first crash-fault-tolerant consensus protocol to combine erasure-coded dispersal with elastic quorums in a dual-path (fast-path/slow-path) design. Built on Fast Paxos, it commits in a single round trip on the fast path — with clients proposing directly to acceptors — and falls back to a leader-driven classic path under contention or failure, all while cutting communication cost to one third (or one fifth) of Fast Paxos at equal latency.

**Authors**: Ritwik Kerur, Dahlia Malkhi, Amit Wieder. arXiv:2612.12481, 8 Dec 2026, cs.DC.

## Problem Statement

Erasure coding reduces the bandwidth and storage costs of distributed consensus, and dual-path protocols (one-round-trip fast path when conditions are favourable, multi-round classic path as safety net) are a natural fit. But integrating coded dispersal with *elastic* quorums — where each proposer may pick its own quorum size per proposal — breaks the classical safety argument: fragments of a coded value can be dispersed across rounds whose quorums overlap in unanticipated ways, so a leader may adopt or override a value it has not adequately seen.

## Key Contribution

- **Fast-eAID**: erasure-coded dispersal + elastic quorums + Fast Paxos dual-path, the first protocol to combine all three.
- **Elastic quorum selection with no metadata overhead**: every proposer independently chooses its quorum size per proposal, trading per-acceptor data volume against the number of responses it must await.
- **A safe-adoption criterion**: the substantive change at the heart of consensus safety — governing when a leader may adopt or override a coded value whose fragments may be dispersed across rounds with differing quorum sizes. Correctness is proved, establishing the algorithmic foundations.
- **Seamless path switching via eAID**: incorporating the eAID asynchronous dispersal scheme lets the protocol switch between fast and classic paths *without re-encoding*.

## Technical Approach

Evaluation is both analytical and simulated: the authors derive communication, storage, and latency costs of each path against Classic and Fast Paxos, then run Monte Carlo simulation under a geo-distributed network model.

## Results

In an 11-acceptor cluster tolerating 5 failures:
- Fast-eAID commits at the **same latency as Fast Paxos** with **one third of the communication cost**;
- **one fifth** of the communication cost when a proposer widens its quorum to the full cluster (the elastic-quorum trade made available per proposal).

## Relevance to Our Domain

Consensus bandwidth is a real line item in geo-distributed etcd/ZooKeeper-style control planes and in our Kubernetes/distributed-systems coverage. Fast-eAID shows erasure coding has matured from a storage technique into a consensus primitive, and the safe-adoption criterion is the key theoretical takeaway: elastic quorums are only safe with a revised adoption rule, which any future coded-consensus implementation must respect.

## References
- Paper: https://arxiv.org/abs/2612.12481
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.12481
- Related in vault: [DejaVu: Plurality Consensus](explanation-dejavu-plurality-consensus-first-repetition.md)
