---
title: 'DP-RAG: Dual-Database Document Supply-Chain Poisoning in Retrieval-Augmented
  Generation'
diataxis: How-to Guide
domain: security-privacy
topic: supply-chain
source: 'arXiv: DP-RAG: Dual-Database Document Supply-Chain Poisoning in Retrieval-Augmented
  (arXiv:2612.15364)'
source_url: https://arxiv.org/abs/2612.15364
date: 2026-12-10
keywords:
- knowledge-base
- supply-chain
- security-privacy
- how-to
---
# DP-RAG: Dual-Database Document Supply-Chain Poisoning in Retrieval-Augmented Generation

## Overview
Renugadevi N, Kembu, Nocera, Sheth & P (submitted 2026-12-09) introduce **DP-RAG** (Dual-database Poisoned RAG), a reproducible red-teaming framework that maintains **parallel clean and poisoned vector stores** to systematically isolate document supply-chain poisoning in RAG deployments under **black-box constraints** — no access to model weights or pipeline code required.

## Problem Statement
RAG introduces security vulnerabilities along the document supply chain, but prior security studies evaluate isolated attack techniques, rely on rigid binary metrics, or assume unrealistic privileges (weights, pipeline code). Without a controlled clean-vs-poisoned baseline, it is hard to attribute retrieval/generation degradation to poisoning itself.

## Key Contribution
- A **dual-database framework**: identical corpus, one clean store and one poisoned store, enabling controlled isolation of supply-chain poisoning effects end-to-end (retrieval + generation).
- **Three poisoning archetypes**, delivered as publication-style adversarial documents:
  1. **Keyword stuffing** for retrieval anchoring,
  2. **Resource exhaustion** for context-window bloating,
  3. **Unicode manipulation** for parsing evasion.
- **Four complementary metrics** measuring attack progression across retrieval and generation: retrieval rank, semantic divergence, attack success rate (ASR), and pairwise head-to-head Elo ratings.

## Results
Across 400 query executions on an academic corpus with a **9.6% poison ratio**: **91.5% mean ASR**, **100% top-k retrieval penetration**, average poison retrieval rank **1.4**, and a **+202 Elo rating displacement** toward compromised outputs. Cross-family validation yields a 90% success rate — document supply-chain poisoning is a **systematic, model-agnostic vulnerability** (arXiv abstract, verified 2026-12-10).

## How to use this for auditing (procedure)
1. **Stand up twin stores.** Mirror your production corpus exactly; introduce candidate adversarial documents (keyword-stuffed, context-bloating, Unicode-evasive) into the poisoned copy only.
2. **Run identical queries against both stores.** Use a probe set covering compliance, medical and other high-stakes claims.
3. **Measure the deltas between stores** on the paper's four metrics — retrieval rank, semantic divergence, ASR, and Elo displacement of compromised answers.
4. **Test each attack archetype** against your embedding/retrieval stack; do not assume robustness transfers across corpora or model families.
5. **Re-run after each defense** (deduplication, provenance filtering, Unicode normalization) and record residual vulnerability — high top-k penetration at low poison ratios (≈10%) is the threat-model baseline to beat.

## Relevance to Our Domain
Fills a gap in both our RAG notes and our supply-chain thread: poisoning framed as a **document supply-chain** problem (adversarial documents entering the corpus), with a reproducible, black-box, dual-store evaluation harness rather than one-off attack demos. Directly actionable for anyone operating retrieval over third-party document feeds (vendor docs, package registries, CVE feeds).

## References
- Paper: https://arxiv.org/abs/2612.15364
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.15364
- Related in vault: `explanation-ragas-rag-evaluation.md`, `explanation-evasive-retrieval-poisoning-web-skills.md`
