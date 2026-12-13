---
title: 'From Code Changes to Slowdowns: An Empirical Study of Performance Regressions
  in Open-Source Database Kernels'
diataxis: Explanation
domain: developer-tools-practices
topic: ci-performance
source: 'arXiv: From Code Changes to Slowdowns: An Empirical Study of Performance
  Regressions (arXiv:2611.36905)'
source_url: https://arxiv.org/abs/2611.36905
date: 2026-12-01
keywords:
- knowledge-base
- ci-performance
- developer-tools-practices
- explanations
---
# From Code Changes to Slowdowns: An Empirical Study of Performance Regressions in Open-Source Database Kernels

## Overview

The first cross-system empirical study of **code-change-induced performance regressions** in database kernels. A change can leave every query result correct while making a workload far slower — invisible to result-checking tests. By scanning over 2.1 million commits across nine open-source systems (from embedded SQLite to distributed TiDB), the authors identify 668 publicly confirmed regression families and systematically characterize where they occur, what causes them, how traceable they are, and how well existing detectors catch them.

## Problem Statement

Performance regressions from code changes are a known failure class, but little was known about their *distribution*: which kernel modules do they concentrate in, which change types cause them, and can we trace a slowdown back to the introducing commit? Equally important: do the detectors (APOLLO, AMOEBA, etc.) and developer benchmarks actually catch these regressions when replayed on historical builds?

## Key Contribution (empirical reference data)

**Corpus & scope**
- 2.1M+ commits and related reports scanned across **9 open-source DB systems** (SQLite → TiDB).
- **668 publicly confirmed regression families** in kernel code identified.

**Where regressions occur**
- Query optimization is the single largest module: **27.4%** of families.
- Execution + storage together account for more: **36.8%**.
- The leading module differs by system architecture — there is no universal hotspot.

**What causes them**
- Extra work on a hot path, plan changes, and concurrency/coordination changes cause **61.8%** of families.

**Traceability**
- **>95%** of families map to changed code (the slowdown is attributable to *some* diff).
- Only **43.7%** identify the specific *introducing* change — and that subset over-represents plan changes, which are easier to pinpoint.

**Detector evaluation** (22 regressions replayed on historical builds; 9 configurations of 4 detectors incl. APOLLO and AMOEBA + 3 developer benchmarks)
- Most timing alerts fire for slowdowns that the regression's own fix does *not* remove — alert noise is structural, not incidental.
- Detectors reach only **7** of the 22 regressions; developer benchmarks reach **none**.
- Root cause: benchmark workloads rarely contain the trigger conditions of the regression.

## Technical Approach

The methodology combines large-scale commit/report mining (correlating performance reports with kernel diffs) with controlled replay: historical builds are checked out, the 22 selected regressions are reproduced, and detectors/benchmarks are run against them under identical conditions. This separates "can a detector see *some* slowdown" from "can it catch *this* regression."

## Results / Takeaways

- Performance regressions are spread across the kernel but cluster in plan-sensitive and concurrency-heavy code paths.
- Change-level traceability is the weak link: 56%+ of families cannot be tied to their introducing commit with current tooling.
- Existing detectors and benchmarks have poor recall on real change-induced regressions because their workloads don't exercise the changed behavior — the paper calls for **change-directed testing** that varies exactly the workload dimensions a change puts at risk.

## Relevance to Our Domain

- Direct input to CI performance strategy: static benchmark suites are insufficient for catching change-induced slowdowns; test selection should be conditioned on what the diff touches (plan-sensitive code → planning workloads, concurrency changes → contention workloads).
- The traceability gap (>95% map to *a* change, 43.7% to *the* change) quantifies why blameless performance review is hard — relevant to our CI/CD patterns and incident-response coverage.
- Pairs with FastCI and build-prediction notes: this is the "what to test when" problem for non-functional regressions.

## References

- Paper: https://arxiv.org/abs/2611.36905
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.36905
- Status: under review at IEEE Transactions on Dependable and Secure Computing
