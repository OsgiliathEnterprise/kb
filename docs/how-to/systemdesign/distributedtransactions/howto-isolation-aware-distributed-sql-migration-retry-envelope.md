---
title: 'Isolation-Aware Migration from Legacy Relational Databases to Distributed
  SQL: Measuring and Containing Transaction Retry Risk in AI-Assisted Modernization'
diataxis: How-to Guide
domain: system-design
topic: Distributed-Transactions
source: 'arXiv: Isolation-Aware Migration from Legacy Relational Databases to Distributed
  (arXiv:2612.04651)'
source_url: https://arxiv.org/abs/2612.04651
date: 2026-12-06
keywords:
- knowledge-base
- Distributed-Transactions
- system-design
- how-to
---
# Isolation-Aware Migration from Legacy Relational Databases to Distributed SQL: Measuring and Containing Transaction Retry Risk in AI-Assisted Modernization

## Overview
LLMs are increasingly used to translate schemas and procedural code when migrating from single-node relational databases to distributed SQL. But translation fixes *syntax*, not *behavior*: applications written for lock-based read-committed isolation silently meet optimistic serializable concurrency control on the target, and serialization aborts surface only under production contention. This paper makes that behavioral gap a first-class migration concern and shows how to measure and contain it.

## Problem Statement
Functional tests pass after LLM-assisted translation because they don't reproduce concurrent contention. Under real load, transactions abort with serialization errors the original code was never written to handle. The failure mode is invisible until cutover.

## How to Contain Retry Risk in an LLM-Assisted Migration (per the paper)
1. **Wrap probabilistic LLM translation in deterministic verification.** The paper proposes eight architecture patterns doing exactly this, integrated into a reference architecture whose cutover is governed by SLOs.
2. **Benchmark contention before cutover with a hot-row microbenchmark.** On a single-hot-row read-modify-write test at 32 concurrent clients, two serializable configurations aborted 79–86% of transaction attempts; a read-committed configuration aborted none — but permitted lost updates for that code shape.
3. **Test isolation sensitivity at low client counts.** Welch tests show the serializable-vs-read-committed gap is statistically significant from just four clients upward; the two serializable engines differ by a smaller but still significant 6–9 points.
4. **Check whether clients share rows.** Aborts vanish when hot rows are no longer shared — row-sharing analysis predicts exposure.
5. **Deploy a bounded retry envelope.** Retrying flagged transactions converts almost all aborts into commits at a 5.5× throughput cost vs. read-committed. On a mixed workload, unmodified code exposed application-visible failures in 11–28% of transactions; wrapping scanner-flagged transactions removed 99.3% of them, with significant throughput cost only at 32 clients.
6. **Run an isolation-risk scanner ahead of time.** The heuristic scanner classified all 21 objects of a small author-built corpus correctly (recall 95% CI: 0.74–1.00).

## Relevance to Our Domain
A concrete, quantified case study for AI-assisted modernization: LLM translation is necessary but insufficient, and transaction-isolation semantics are the hidden migration risk when moving to optimistic serializable engines (Spanner/ CockroachDB/YugabyteDB class). The retry-envelope + scanner + SLO-governed cutover pattern is directly reusable in any distributed-SQL migration runbook.

## References
- Paper: https://arxiv.org/abs/2612.04651 (GICITE 2026)
- Related in vault: [[explanation-acid-vs-base-distributed-transactions]], [[explanation-idempotent-operations-where-they-apply]]
