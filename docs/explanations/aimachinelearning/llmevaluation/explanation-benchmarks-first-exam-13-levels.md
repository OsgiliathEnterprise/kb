---
title: 'Benchmarks'''' First Exam: 13 Levels of AI Benchmarks'
diataxis: Explanation
domain: ai-machine-learning
topic: llm-evaluation
source: 'arXiv: Benchmarks'''' First Exam: 13 Levels of AI Benchmarks (arXiv:2612.02337)'
source_url: https://arxiv.org/abs/2612.02337
date: 2026-12-02
keywords:
- knowledge-base
- llm-evaluation
- ai-machine-learning
- explanations
---
# Benchmarks' First Exam: 13 Levels of AI Benchmarks

**Authors:** Koutian Wu, Ergan Shang (cs.AI, submitted 2026-12-01)

## Overview

Every month a stream of new benchmark papers promises to measure research progress, self-improvement, or discovery — but nobody had placed that stream on a single scale. This paper performs the first census: it takes every record collected by Benchmark Radar from July–November 2026 and grades each one on **BFE 1.0**, a thirteen-level scale (L0–L12) ordered by how hard the ability is that a passing score requires, ranging from simple retrieval at the bottom to predicting any state of the world at the top.

## Problem Statement

- Benchmark output has exploded, yet there is no common yardstick comparing what different benchmarks actually demand.
- Without a scale, "harder benchmark" claims are unfalsifiable — harder for whom, and in what dimension?
- A second hidden question: are new benchmarks testing *known* answers at higher difficulty, or genuinely unknown questions?

## Key Contribution

- **BFE 1.0 scale (L0–L12):** a difficulty-ordered taxonomy of benchmarked ability, from retrieval to open-world state prediction.
- **Full census:** 33,735 records — 29,891 papers/repositories/datasets drawn from 41 discovery sources plus 3,844 catalog benchmarks from six leaderboards and registries.
- **Methodology with audit trail:** a model labeller first decides whether a record introduces an AI benchmark at all, then assigns a level *only when the text supports it* (no forced classification). A blind second labeller from a different model family re-labeled a random 1,500-record sample.
- **Headline finding:** only **1 of 4,631** levelled benchmark records (4,525 after exact-identifier deduplication) asks a question whose answer nobody held when it was posed.

## Results

- **74.0%** of levelled new benchmarks still score a single fixed answer to a known question — and that share did *not* fall between August and November 2026.
- Inter-labeller reliability: agreement on "is this a benchmark?" at **κ = 0.78**; the second labeller reproduces the level distribution but assigns a level to fewer records (conservative, not divergent).
- The paper's framing: **"Hard is not the same as unknown"** — the field keeps building harder exams for answers it already has.

## Relevance to Our Domain

This is a meta-evaluation result that should shape how we read any new benchmark claim in this KB: a 13-level capability scale gives us vocabulary to ask *what level* a claimed advance actually probes, and the census numbers (74% single-answer, 1/4631 genuinely unknown) are a strong prior against "novel capability" marketing. When we evaluate or cite benchmarks in LLM-evaluation notes, BFE's level assignment is a useful external calibration point.

## References

- Paper: https://arxiv.org/abs/2612.02337 (submitted 2026-12-01, cs.AI)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.02337?fields=citationCount,year
- Related: [[explanation-skillsbench-lift-coverage-audit]] — auditing what a benchmark's coverage claims actually cover
