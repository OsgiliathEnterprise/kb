---
title: 'BenchCT: Certificate Transparency for ML Benchmarks'
diataxis: Explanation
domain: security-privacy
topic: model-provenance
source: 'arXiv: BenchCT: Certificate Transparency for ML Benchmarks (arXiv:2612.10314)'
source_url: https://arxiv.org/abs/2612.10314
date: 2026-12-08
keywords:
- knowledge-base
- model-provenance
- security-privacy
- explanations
---
# BenchCT: Certificate Transparency for ML Benchmarks

## Overview

Leaderboards are how regulators, customers, and the public learn what a model can do — yet no current practice simultaneously guarantees the four properties that make a score trustworthy. BenchCT ports the web-PKI idea of certificate transparency to ML benchmarking: a **model authority** (the analogue of a certificate authority) evaluates models inside confidential VMs, pre-registers its analyses, and publishes every certificate to an append-only log so the public can verify scores without taking the evaluator's word.

## The Four Required Properties (reference table)

| Property | Guarantee | Status in current practice |
|---|---|---|
| Contamination avoidance | Benchmark content kept out of the model's training data | Not achieved together with the others |
| Faithful execution | The benchmark actually ran as described | Not achieved together with the others |
| Completeness | Every benchmark run is recorded | Not achieved together with the others |
| Public verifiability | Anyone can confirm scores without trusting the evaluator | Not achieved together with the others |

BenchCT's claim: all four, at once, without exposing model weights or benchmark contents.

## Architecture / Mechanism

- **Model authority**: a new trusted role, analogous to a certificate authority, whose job is to evaluate models against benchmarks and issue a publicly verifiable performance certificate — while keeping model weights and benchmark data confidential.
- **Confidential VMs**: the evaluation executes inside CVMs, providing the integrity of execution and the confidentiality of both sides (weights, benchmark).
- **Pre-registration**: the model authority must register every planned analysis *before* benchmarking begins — accountability applies to the authority itself, not only to evaluated model vendors.
- **Append-only log**: every issued certificate enters a transparency log, enabling public detection of cherry-picking and other benchmark-gaming practices.

## Measured Overhead

| Dimension | Value |
|---|---|
| Models evaluated | Qwen2.5-7B, Llama-3.1-8B, Mistral-7B |
| Benchmarks | MMLU, HumanEval, SWE-bench Lite |
| Runtime overhead vs same hardware outside CVM | 7.9–32.1% (attributed by authors to CPU-only inference) |
| Score change inside vs outside CVM | None observed |

## Design Notes & Limits

- The overhead band is not intrinsic to confidential computing per se — the authors attribute it to CPU-only inference, so GPU-attested CVM configurations would change the economics.
- Trust shifts, not disappears: the model authority becomes the PKI-critical component; pre-registration + append-only log are what keep *it* accountable.

## Relevance to Our Domain

Our model-provenance and llm-evaluation topics need a vocabulary for "trustworthy leaderboard claim" — this is it: contamination, faithful execution, completeness, public verifiability. Use the four-property checklist when assessing vendor evaluations, and cite BenchCT as the reference design when arguing for verifiable-evaluation infrastructure in agent and model procurement.

## References

- Paper: https://arxiv.org/abs/2612.10314 — Shan, Sirone Jegan, Vaccaro, Fernandes (arXiv, Dec 2026)
- Related: [[explanation-self-activating-llm-backdoors]] (why evaluator trust matters as models get adversarially armed)
