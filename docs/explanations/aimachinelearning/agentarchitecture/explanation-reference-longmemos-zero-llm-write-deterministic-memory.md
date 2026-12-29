---
title: 'LongMemOS: Zero-LLM-Write Deterministic Long-Term Memory for Enterprise AI
  Agents'
diataxis: Explanation
domain: ai-machine-learning
topic: agent-architecture
source: 'arXiv: LongMemOS: Zero-LLM-Write Deterministic Long-Term Memory for Enterprise
  AI (arXiv:2612.04831)'
source_url: https://arxiv.org/abs/2612.04831
date: 2026-12-29
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- explanations
---
# LongMemOS: Zero-LLM-Write Deterministic Long-Term Memory for Enterprise AI Agents — Technical Reference

**Authors:** Yi Wang. (cs.AI, December 2026; also archived on Zenodo, DOI: 10.5281/zenodo.24623205)

## Overview

LongMemOS is a **single-executable Rust memory operating system** for long-horizon enterprise agents whose write path uses **zero LLM calls and zero learned embeddings**. Incoming turns are persisted deterministically to an encrypted append-only store; conflict tracking and multi-path retrieval are decoupled from writes. The design targets the cost, coupling, and provenance problems of LLM-based memory pipelines in production.

## Problem Statement

Enterprise agents must preserve evolving facts, implicit preferences, and policy revisions across extended multi-session histories. Existing agent-memory pipelines typically invoke an LLM (and dense embeddings) **at write time** to extract facts or rewrite summaries — adding per-turn inference cost, coupling the memory layer to a model endpoint, and losing provenance when summaries are rewritten.

## Architecture Specifications

| Component | Specification |
|---|---|
| Implementation | Single-executable Rust binary (frozen build SHA-256: `6fe5dc92…`) |
| Write path | Zero-LLM, zero-learned-embedding — no model inference per turn |
| Storage | Encrypted, append-only local store; records split at **32 KiB UTF-8 boundaries** |
| Ordering / integrity | Server-assigned **monotonic sequence numbers**; **SHA-256 verification** |
| Indexing | Embedded lightweight graph index |
| Conflict tracking | Explicit **supersedes chains**, decoupled from writes |
| Consolidation | Optional, asynchronous (never on the write path) |

## Benchmark Results

Evaluated with one frozen binary across five public benchmarks / six sets — **10,957 evaluations** total:

| Benchmark | Result |
|---|---|
| LongMemEval-S | 95.40% (477/500) |
| LongMemEval-M | 92.40% (462/500) |
| LoCoMo Cat 1–4 | 92.86% (Cat 5: 65.02%) |
| BEAM 1M/10M subsets | 71.22% pass (641/900; mean 65.24%) |
| PersonaMem-v2 128k | 75.92% mean (80.36% pass, 65.42% ≥ 0.9; 5,000 items) |
| MemoryAgentBench | 75.92% micro-avg (66.96% four-cap pooled; 64.75% paper-grouped R@10; 63.64% R@5; 91.00% CR-SH; 10.00% CR-MH; 2,071 items) |

## RSS enrichment — score interpretation (2026-12-29)

The RSS reading guide adds an important boundary around the benchmark numbers:

- LongMemEval-S and LongMemEval-M each contain **500 questions**; M uses longer histories, and the score is the share answered correctly.
- Distinguish an ad-hoc demo, a public leaderboard run, and a frozen-binary audited evaluation. The reported LongMemOS figures are a **vendor run on a public suite**, not an independent lab reproduction.
- A high answer-accuracy score does not establish point-in-time reconstruction, permission-boundary enforcement, or verified offline export.

When evaluating a memory system, request the frozen artifact and scoring specification, then test dated reconstruction, retrieval authorization, and offline exit verification. The audit kit makes the evaluation repeatable; it does not open the closed-source runtime or make cross-vendor scores directly comparable.

## Performance / Resource Profile

- **167 ms cold start** (frozen build); ~75 MB typical RSS; ~195 MB peak on BEAM-10M
- **USD 0 write-time model fee** — no per-turn inference cost
- Separate v2.1 measurements: 40.3 ms cold start (Linux/WSL2), 59.3 ms (Windows)

## Artifacts Released

- Sanitized audit kit with all 10,957 evaluation records (github.com/LongmemOS/longmemos-benchmarks)
- Offline verifier
- UAMP v0.2.0 specification
- Failure diagnostics

## Relevance to Our Domain

A reference point for **deterministic, auditable agent memory**: the zero-LLM write path is a direct counterpoint to the LLM-summarization pipelines discussed in other KB memory notes (LEDGER, Jetriever, CoReMem), and its append-only + sequence-number + SHA-256 design is a template for provenance-preserving memory in regulated/enterprise settings. The full benchmark table gives concrete baselines for long-term-memory evaluation.

## References

- [LongMemOS paper (arXiv:2612.04831)](https://arxiv.org/abs/2612.04831)
- [Semantic Scholar record](https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.04831)
- [Zenodo record](https://doi.org/10.5281/zenodo.24623205)
- [RSS reading guide: Mem0 benchmark evaluation metrics](https://dev.to/longmemos/mem0-benchmark-evaluation-metrics-how-to-read-agent-memory-scores-541g)
