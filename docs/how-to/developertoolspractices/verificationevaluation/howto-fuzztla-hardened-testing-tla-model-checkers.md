---
title: 'Who Checks the Model Checkers: Hardened Testing of TLA+ Tools'
diataxis: How-to Guide
domain: developer-tools-practices
topic: verification-evaluation
source: 'arXiv: Who Checks the Model Checkers: Hardened Testing of TLA+ Tools (arXiv:2612.06013)'
source_url: https://arxiv.org/abs/2612.06013
date: 2026-12-03
keywords:
- knowledge-base
- verification-evaluation
- developer-tools-practices
- how-to
---
# Who Checks the Model Checkers: Hardened Testing of TLA+ Tools

## Overview
Frontier AI tools now adopt the TLA+ trifecta (TLC, Apalache, TLAPS) for protocol verification alongside Lean 4 — and LLMs increasingly rely on model-checker verdicts to guide specification and verification work. This paper presents **FuzzTLA**, a framework for systematic, hardened testing of the two TLA+ model checkers, TLC and Apalache, and reports the bug census it produced: **110 issues** found between August and December 2026 while the framework was being built.

## Why It Matters (the threat model)
A bug in a verification tool has two consequences:
1. **False negative** — misguides AI-driven proof search (wasted effort, wrong directions).
2. **False positive** — gives designers false confidence in a protocol, *which an attacker's AI tool can exploit*. This is the security-critical direction.

## Method (how to harden-test a model checker)
- **Differential testing as the backbone.** Run both checkers on the same generated inputs and cross-check their verdicts; disagreement = candidate bug.
- **Fallback differential axis.** For features Apalache does not support, compare **single-worker TLC against multi-worker TLC** — parallelism bugs surface as worker-count-dependent verdicts (one such race condition was found).
- **Test generation mix.** Property-based testing + mutation + metamorphic testing, combined with random graph generation for the input models.

## Results — bug census (Aug–Dec 2026)
| Component | Issues | Notable |
|---|---|---|
| SANY (parser) | 4 parsing bugs | one regression |
| TLC | 4 defects causing incorrect verdicts | one a race condition |
| Apalache | 17 issues | — |
| Manyan (counterexample tooling) | 21 issues | one causing incorrect verdicts |
| Java overrides of TLA+ Community Modules | 2 issues | — |
| Performance | 9 issues | — |
| **Total** | **110** | |

## Process note
The authors report that the work "would not have been feasible for a single researcher in several months without frontier AI tools" — Claude Code, OpenAI Codex, and Moonshot Kimi were used to develop the framework and triage findings. The meta-lesson: AI accelerates *finding* tool bugs, which raises the stakes of fixing them before AI consumes the verdicts at scale.

## Relevance to Our Domain
A template for **meta-testing verification tooling**: differential execution + multi-strategy generation is directly transferable to any pair of equivalent tools (linters, SAST engines, proof assistants). It also reframes checker output as a *security surface* in AI-assisted development pipelines — when LLMs act on "QED", the checker's soundness budget matters as much as the specification's. Complements the performance-claims verification note in this topic: both treat tool output as claims to be independently checked.

## References
- Paper: https://arxiv.org/abs/2612.06013
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.06013
- Author: Igor Konnov
