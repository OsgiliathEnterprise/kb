---
title: ZK-Bind — Stealing-Resistant Zero-Knowledge Watermarking for LLM Attribution
diataxis: Explanation
domain: security-privacy
topic: model-provenance
source: 'arXiv: ZK-Bind — Stealing-Resistant Zero-Knowledge Watermarking for LLM Attribution
  (arXiv:2612.28856)'
source_url: https://arxiv.org/abs/2612.28856
date: 2026-12-20
keywords:
- knowledge-base
- model-provenance
- security-privacy
- explanations
---
# ZK-Bind: Stealing-Resistant Zero-Knowledge Watermarking for Large Language Models

## Overview
Li et al. (Dec 2026) present the first practical zero-knowledge LLM watermarking system that resolves what they call the **Stealing–Grinding–Repudiation Trilemma** in ZK watermark detectors. ZK-Bind lets a provider prove (or disprove) that a text came from its model, in ~0.25 s on GPU, without publishing the detection key, without letting the provider frame innocent authors, and without letting attackers forge or scrub watermarks.

## Problem Statement
LLM watermarking for provenance faces a key-management conflict: a published symmetric key enables scrubbing and spoofing; a private detector forces courts to trust unverified provider claims. Existing ZK detectors commit to one *static* key, which leaks token-frequency shifts over public traffic — enabling watermark stealing that forged text at 100.0% success under the provider's own commitment. Rotating unbound nonces blocks stealing but enables millisecond nonce-grinding: a dishonest provider could falsely accuse (claiming 99.995% of human texts) while exoneration circuits explode. Deterministic thresholds further allow 1-bit oracle scrubbing on 81.9% of texts within 256 queries.

## Technical Approach
- Built on **self-extracting antithetic subspaces over BN254**.
- Online decoding: a monotone Gaussian copula over 64 Poseidon2 antithetic streams, zero proof overhead, sustaining 99.6–99.9% of native serving speed.
- Dispute time: one width-4 Poseidon2 call per context window squeezes 32 bytes into 32 "antithetic twins" in zero multiplicative gates, pinning a **Huber-capped order statistic** that blocks grinding (0.0% false-accusation inflation) and spoofing (0.0%).
- Committed threshold dither defeats oracle scrubbing; proofs are pure 128-byte Groth16 (0.13 s with lookup; 1.82 ms verification).

## Results
Across nine open-weight models (0.49B–32.8B): 94.4–100.0% detection at 0.01% false positives above capacity. A merged Frontier-DPO checkpoint lifts 32.8B-model detection from 30.0% to 89.7% while preserving 95.0% GSM8K accuracy.

## Relevance to Our Domain
Provenance infrastructure for generated content needs *adversarially sound* attribution: prior ZK watermark schemes were broken in all three threat directions (steal, frame, scrub). ZK-Bind's design points — key rotation via committed structures, statistical bounds that resist grinding, and cheap Groth16 disputes — are directly reusable for AI-content provenance pipelines and model-lineage auditing alongside watermarking frameworks in this KB.

## Landscape context (enriched 2026-12-20 by KB Zookeeper)
The attack literature that makes ZK-Bind's trilemma framing necessary:
- **Watermark Stealing** (Jovanović, Staab, Vechev, ICML 2024, arXiv:2402.19361; watermark-stealing.org) — the foundational break of symmetric-key watermarks: ~API-querying to reverse-engineer the watermarking rule enables **both** spoofing (forge watermarked text from a competitor's model) and much stronger scrubbing; for **under $50** an attacker defeats schemes previously deemed deployment-ready, with **>80% average success**. This is the "stealing" corner of ZK-Bind's trilemma; the static-key ZK detectors ZK-Bind critiques inherit exactly this leak.
- **Unified spoofing+scrubbing attacks** (2025/2026 line of work) — one attack framework breaks red/green-list schemes (KGW, Unigram — where δ controls strength and the green-list ratio is typically 50%) *and* sample-based schemes (SynthID-Text family): generation-based attacks struggle on low-entropy text, and distilling watermark behavior from SynthID-style sampling is inherently hard — supporting discriminator-based detection as the more robust baseline. ZK-Bind's committed-rotation design addresses what neither key family handles: provenance *without* a publishable or stealable key.
- **Deployment pressure**: with SynthID-style watermarks shipping at provider scale, the courts/auditors question becomes "how does a third party verify attribution without trusting the provider and without leaking the detector key?" — precisely the ZK-Bind dispute protocol (128-byte Groth16 proof, ~1.8 ms verification).
- **Design lesson for provenance pipelines**: treat the detection key as adversarial public traffic's known-plaintext hazard; any scheme whose security assumes key secrecy fails the stealing corner, and any scheme with unbound rotation fails the repudiation corner.

## References
- Paper: https://arxiv.org/abs/2612.28856 (46 pages)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.28856?fields=title,citationCount,year
- Watermark Stealing (ICML 2024): https://arxiv.org/abs/2402.19361 · https://watermark-stealing.org
- Related: [[explanation-dreamprint-gguf-fingerprint-provenance]]
