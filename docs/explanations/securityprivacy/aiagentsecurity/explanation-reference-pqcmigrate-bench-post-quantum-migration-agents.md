---
title: 'PQCMigrate-Bench: Can LLM Agents perform Real-World Post-Quantum Cryptographic
  Migrations?'
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: PQCMigrate-Bench: Can LLM Agents perform Real-World Post-Quantum Cryptographic
  (arXiv:2612.06106)'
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

## Benchmark Internals (from full paper, arXiv:2612.06106v1)
**Task composition:** 1 binding task, 17 extensions (new key format or exchange added to an existing protocol), 2 partial protocol redesigns, 2 full PQC algorithm implementations. Reference patches touch 1–19 files (median 8, excluding dependency files). Schemes covered: ML-KEM, ML-DSA, SLH-DSA, plus historical Kyber and Falcon changes.

**Repos include:** Go crypto (SSH), rPGP (3 tasks), Xray-core (2), rustls (2), OpenSSH-adjacent clients (AsyncSSH, SSH.NET, Apache MINA SSHD), OpenSSL, PuTTY, age, Keycloak, Skywire, pdfsign, Activeledger.

**Harness:** both models ran the *same* ReAct agent in Inspect AI (UK AI Security Institute), with a shell and an offline checkout (no upstream history, no network), capped at ~$2 API cost per task. The grader runs in a separate offline container, discards agent edits to tests, and rejects patches touching prescribed dependency files. Required tests are selected by comparing base vs gold revisions; for 21 tasks, 78 stub variants of the reference code (one component stubbed each) enable per-component failure attribution.

**Key fine-grained results:**
- GPT-6.2 Sol 12/22, GLM 5.3 Flash 11/22; each resolved the binding task and 10 of 17 extensions. **No protocol redesign was resolved by either model** (Skywire Noise handshake, Xray VLESS). GPT alone resolved OpenSSL (ML-KEM-768 implementation); GLM resolved neither algorithm-implementation task.
- **Zero regression-test failures across all 44 attempts** — every failure was in the requested change itself; agents do not break existing behavior, they fail to add correct new crypto.
- Near-misses are common: 4 unresolved submissions per model passed ≥80% of the change tests (e.g., GLM's age patch 243/245).
- **Signature failure mode (interoperability):** GLM's SSH.NET patch passed all 33 regression tests but hashed the ML-KEM shared secret with SHA3-256 before combining with X25519 — the spec requires SHA-256 over the concatenation. Two copies of the patched library agreed on the *same wrong key*; only the hidden OpenSSH interop test caught it. Similarly, GPT's Skywire patch passed a handshake test between two upgraded peers but failed fallback to a classical-only peer.
- **Verification gap:** 19 of GLM's 22 attempts ran at least one test vs only 13 for GPT; on the 3 tasks only GLM resolved, GPT stopped after 4–16 tool calls and ran no tests. Exploration consumed 64–72% of tool calls.

## Migration Deadline Context
NIST deprecates quantum-vulnerable public-key algorithms after 2030 and disallows them after 2035; standardized algorithms are ML-KEM (key establishment) and ML-DSA / SLH-DSA (signatures). OpenSSH ≥10.0 already defaults to the hybrid `mlkem768x25519-sha256` exchange (ML-KEM + X25519), the exact pattern several benchmark tasks ask agents to reproduce.

## Relevance to Our Domain
PQC migration is a concrete, time-boxed DevSecOps workload that every team with public-key cryptography will face; this benchmark quantifies how far agentic tooling currently gets on it and where it breaks (KEM logic). It complements the post-quantum Wi-Fi key-establishment design note in this KB's network security topic: the protocol side is being designed, and this paper measures whether agents can implement it. The released benchmark + harness are directly reusable for regression-testing agentic crypto tooling.

## References
- Paper: https://arxiv.org/abs/2612.06106
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.06106
- Authors: Krishna Upadhyay, Daniel Liu, A. B. Siddique, Umar Farooq
