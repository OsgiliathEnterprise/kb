---
title: 'PQCImplement-Bench: Evaluating LLMs on Implementing NIST Post-Quantum Standards
  in Production Cryptographic Libraries'
diataxis: Explanation
domain: security-privacy
topic: quantum-cryptography
source: 'arXiv: PQCImplement-Bench: Evaluating LLMs on Implementing NIST Post-Quantum
  Standards (arXiv:2612.03088)'
source_url: https://arxiv.org/abs/2612.03088
date: 2026-12-03
keywords:
- knowledge-base
- quantum-cryptography
- security-privacy
- explanations
---
# PQCImplement-Bench: Evaluating LLMs on Implementing NIST Post-Quantum Standards in Production Cryptographic Libraries

## Overview
A large-scale quantum computer would break the public-key cryptography protecting today's communications, and NIST has standardized **ML-KEM, ML-DSA, and SLH-DSA (FIPS 203–205)** as replacements that real cryptographic libraries must implement. PQCImplement-Bench (Saha Dip, Fakorede, Siddique, Farooq) measures whether coding agents can actually turn such a standard into a **working, conforming patch for an existing library** — the exact task security teams will face during the post-quantum migration. It comprises 15 tasks derived from 14 real pull requests across nine repositories and seven languages, each pairing a pre-change repository snapshot with a reviewed specification of requirements and interfaces, and grades patches with two independent oracles that separate in-repository correctness from conformance to the standard.

## Problem Statement
Prior coding-agent benchmarks test general code tasks; none measure the ability to implement a *cryptographic standard* inside a mature library, where success requires both passing the library's own tests **and** matching NIST validation vectors. The migration window is bounded (quantum harvest-now-decrypt-later), so teams need to know which agent/model pairs can be trusted with PQC integration work — and what level of specification they require.

## Benchmark Design (Reference)
| Dimension | Value |
|---|---|
| Tasks | 15, derived from 14 real pull requests |
| Repositories | 9 |
| Languages | 7 |
| Task format | pre-change repo snapshot + reviewed spec of requirements & interfaces |
| Oracle 1 (correctness) | relevant repository tests |
| Oracle 2 (conformance) | NIST validation vectors for each standard |
| Standards covered | ML-KEM, ML-DSA, SLH-DSA (FIPS 203–205) |
| Harness | OpenHands |

## Results (Reference Table)
Three models evaluated in OpenHands:

| Model | Validation vectors — problem statement only | Validation vectors — + interface spec | Repository tests |
|---|---|---|---|
| GPT-6.1-Sol | 29.0% | **100%** | 93.7% |
| Kimi K3.1 Pro | — | 55.8% | 52.4% |
| GLM-5.3-FlashX | — | 6.7% | 0.0% |

Key findings:
- With **only the problem statement**, even the best model (GPT-6.1-Sol) reaches just 29.0% on NIST validation vectors and 18.9% on repository tests — standards implementation is not solvable from a bare prompt.
- Adding the **interface specification** changes the picture dramatically: GPT-6.1-Sol hits 100% on validation vectors; Kimi K3.1 Pro reaches 55.8%; GLM-5.3-FlashX 6.7%. Repository-test pass rates are 93.7% / 52.4% / 0.0% respectively.
- The two oracles diverge: a patch can pass repository tests yet fail standard conformance, and vice versa — both must be reported.

## Relevance to Our Domain
As our post-quantum migration planning progresses (see the NSSA transition advisory note), this benchmark is the first quantitative answer to "can we let a coding agent do the PQC library work?" — and the answer is *yes, with a reviewed interface spec, for the strongest models; no, from a bare prompt*. For our security engineering process: (1) require the NIST validation-vector oracle in any CI that accepts PQC patches, independent of repo tests; (2) treat the interface specification as a mandatory artifact when delegating standards implementation to agents. Related: [[explanation-nssa-pqc-immediate-transition-advisory-dec2026]], [[how-to-post-quantum-wifi-key-establishment-ml-kem]].

## References
- Paper: https://arxiv.org/abs/2612.03088 (Saha Dip, Fakorede, Siddique, Farooq — 10 pages, 6 tables)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.03088
- Dataset & evaluation framework released by the authors (see paper for links)
