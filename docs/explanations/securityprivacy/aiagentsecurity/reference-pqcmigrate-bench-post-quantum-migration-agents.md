---
title: 'PQCMigrate-Bench: Can LLM Agents perform Real-World Post-Quantum Cryptographic
  Migrations?'
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: arXiv
source_url: https://arxiv.org/abs/2612.06106
date: 2026-12-03
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# PQCMigrate-Bench: Can LLM Agents perform Real-World Post-Quantum Cryptographic Migrations?

## Overview
PQCMigrate-Bench is a benchmark that measures whether agentic LLMs can actually carry out post-quantum cryptography (PQC) migrations on real codebases — not toy exercises. It bundles 22 tasks extracted from genuine PQC changes in open-source repositories, plus the agentic harness and hidden test suite used to grade them.

## Benchmark Specification
| Attribute | Value |
|---|---|
| Tasks | 22 |
| Source repositories | 17 open-source projects |
| Languages covered | 9 |
| Task types | Bindings to existing PQC libraries; extensions of protocols and key formats; protocol redesigns |
| Agent setup | ReAct-style agentic loop |
| Grading | Hidden tests, evaluated per component |

**Compatibility constraint baked into the tasks:** because systems upgrade at different times, migrated software must keep working against peers that still use classical algorithms — so hybrid/dual-algorithm paths are part of the problem, not an afterthought.

**Component-level decomposition.** Each migration touches several components — key generation, key encoding, encapsulation, protocol handshakes — and the benchmark grades each one separately, which is what makes the failure analysis possible.

## Results
| Model | Tasks fully resolved | Components passing all tests |
|---|---|---|
| GPT-6.2 Sol | 55% | 67% |
| GLM 5.3 Flash | 50% | 57% |

Most of the gap between the two models sits in **key encapsulation / decapsulation (KEM)** components — the heart of PQC key agreement. In other words, even the best agent resolves only about half of real-world PQC migration work end-to-end.

## Relevance to Our Domain
PQC migration is a concrete, time-boxed DevSecOps workload that every team with public-key cryptography will face; this benchmark quantifies how far agentic tooling currently gets on it and where it breaks (KEM logic). It complements the post-quantum Wi-Fi key-establishment design note in this KB's network security topic: the protocol side is being designed, and this paper measures whether agents can implement it. The released benchmark + harness are directly reusable for regression-testing agentic crypto tooling.

## References
- Paper: https://arxiv.org/abs/2612.06106
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.06106
- Authors: Krishna Upadhyay, Daniel Liu, A. B. Siddique, Umar Farooq
