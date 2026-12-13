---
title: "CAST — Composable Attack Scenarios with Traceable Labels for Provenance IDS"
diataxis: Reference
domain: security-privacy
topic: detection
source: "arXiv"
source_url: "https://arxiv.org/abs/2612.17030"
arxiv_id: "2612.17030"
date: 2026-12-13
keywords:
- knowledge-base
- Intrusion Detection
- Provenance
- Security Benchmarks
- Reference
visibility: public
---

# CAST: A Composable, Regenerable Provenance-IDS Benchmark

## Overview

CAST (Composable Attack Scenarios with Traceable Labels) is a containerized Linux benchmark for training and evaluating **provenance-based intrusion detection systems** (PIDS). Its differentiator is *regenerability*: environment configuration, activity scenarios, telemetry generation and labels are separated, so the same attack can be re-materialized under corrected conditions — something released datasets (the paper names **ADAMGRAPH**, **CARDS**, **StreamSpot**) cannot do once flawed ground truth is baked in.

## Problem Statement

PIDS research depends on datasets whose environments, activities, telemetry, and labels are costly to revise after release. If a design flaw (missing system-call events, broken causal ordering, noisy labels) surfaces post-release, models trained on that corpus cannot be re-validated under corrected conditions; studies quietly inherit the defect.

## Benchmark Specification

| Property | Value |
|---|---|
| Delivery | Reproducible containerized Linux environments |
| Architecture | Decoupled: environment config ⟂ activity scenarios ⟂ telemetry ⟂ labels |
| Ground truth | Derived at trace time, not post-hoc: built-in **causal tracking** of system-call events |
| Provenance fidelity | Preserves causal dependencies; **explicitly emits kernel events missing from OS audit** (auditd gaps) |
| Regenerability | Scenarios re-runnable under corrected configurations with consistent labels |
| Compatibility | Produces data in formats comparable to ADAMGRAPH / CARDS / StreamSpot |
| Artifacts | Dataset, code, docs released (anonymous 2026-12 repository) |
| Length / submitted | 12 pages, 2 figures, 3 tables; 2026-12-10 |

## Key Design Decisions

1. **Trace-time labels via causal tracking** — labels come from the known injected activity's causal footprint rather than after-the-fact annotation, removing label noise at the source.
2. **Composability** — attack scenarios are parameterized units that can be mixed, enabling controlled generalization tests (train on combination A, evaluate on unseen combination B).
3. **Kernel-event completeness** — CAST documents and fills events the standard audit pipeline drops, which otherwise break the provenance graph exactly where APT-like behavior appears.

## How To Use This Note

- Select CAST when you need *re-runnable* ground truth (regression-testing PIDS models, benchmarking label noise sensitivity).
- Use its ADAMGRAPH/CARDS/StreamSpot compatibility for apples-to-apples baseline comparisons.
- Watch for the stated limitation: results are contingent on scenario selection and the Linux audit architecture.

## Related Notes

- [EVIDENCE-anchored Graded Reward Shaping for Provenance APT Detection](explanation-evidence-anchored-graded-reward-shaping-provenance-apt.md)
- [Provenance-Guided Sessionization for Insider Threat Detection](explanation-provenance-guided-sessionization-insider-threat.md)
- [Semantic Detection of Webshell File Inclusion](explanation-semantic-webshell-file-inclusion-detection.md)

## References

- Paper: https://arxiv.org/abs/2612.17030 (Abdulaziz Aldaihan, Shubham Sinhal, Saad Alotaibi, Stefan Maffeis; 2026-12-10)
