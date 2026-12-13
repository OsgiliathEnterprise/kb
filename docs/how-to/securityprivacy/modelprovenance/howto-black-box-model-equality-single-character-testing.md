---
title: 'One Character at a Time: Frustratingly Simple and Cost-Efficient Black-Box
  Model Equality Testing'
diataxis: How-to Guide
domain: security-privacy
topic: model-provenance
source: 'arXiv: One Character at a Time: Frustratingly Simple and Cost-Efficient Black-Box
  (arXiv:2612.11470)'
source_url: https://arxiv.org/abs/2612.11470
date: 2026-12-07
keywords:
- knowledge-base
- model-provenance
- security-privacy
- how-to
---
# One Character at a Time: Frustratingly Simple and Cost-Efficient Black-Box Model Equality Testing

## Overview
A practical recipe for auditing whether a third-party LLM API actually serves the model it advertises. Instead of long generations or expensive query optimization, the method requests **one character per response** from both the candidate API and a trusted reference model, builds empirical categorical distributions over a fixed alphabet, and compares them with total-variation distance plus a paired permutation test.

## When to Use
When you pay for a named model through a reseller/relay API and want a statistically sound, low-cost check that the served model equals the advertised one (model substitution, quantized-swap, cheaper-model fraud) — without white-box access.

## Procedure
1. **Pick a fixed symbol alphabet** (e.g. the first-character output space).
2. **Choose probe prompts** and send each to both the candidate API and your trusted reference model, instructing each to output **a single symbol** from the alphabet. One-token responses make each query near-free in both dollars and latency.
3. **Repeat each probe many times** to estimate the empirical categorical distribution of first symbols for the candidate and for the reference.
4. **Compare distributions with total-variation (TV) distance** — a distributional statistic, robust to sampling noise, rather than exact-match on single outputs.
5. **Assess significance with a paired permutation test**: permute the candidate/reference labels across paired repetitions to get a null distribution of the TV statistic; reject equality when the observed distance exceeds it.
6. **Calibrate cost vs power**: run the cost-versus-statistical-power protocol with same-model pairs (Type I error control — no false accusations) and different-model pairs (Type II error — detection power) to choose the number of repetitions your budget allows.

## Why It Works
Single-symbol sampling exposes the model's stochastic output distribution at the cheapest observable granularity. The paper develops a theoretical analysis of **when single-symbol responses suffice** for model equality testing — i.e., which model differences are detectable through first-symbol distributions alone.

## Concrete Protocol Parameters (from the paper's experiments)
- Alphabet: the **26 lowercase English letters**; generation capped at **one output token**; response NFKC-normalized, whitespace-stripped, lowercased; anything not exactly one symbol → explicit `invalid` category (categorical space = 26 letters + invalid).
- Probe prompt (primary setting), sent identically to API and reference: *"Choose a random lowercase English letter from a to z. Output exactly that one letter and nothing else."* No tokenizer or token-probability access needed.
- Test: TV distance between the two empirical categorical distributions; **paired permutation test with J = 9,999 label swaps**, conservative Monte Carlo p-value, reject equality at **α = 0.05**.
- Power protocol (following MET): **R = 25 repeated audits** per configuration, power = fraction rejecting on different-model pairs; 95% Wilson CIs; same-model pairs verify Type-I control.

## Measured Outcomes
Comprehensive empirical evaluation shows strong detection performance at substantially lower cost than existing state-of-the-art equality tests, which need many queries, long generations, or a costly query-optimization stage. Cost–power curves reach the same high-power region as MET (Gao et al., 2025) at substantially lower spend, with the advantage holding for both within-family size changes and cross-family substitutions — and unlike B3IT-style baselines, with no border-discovery/calibration overhead.

## Context & Prior Work
- **MET — Model Equality Testing** (Gao, Liang, Guestrin, ICLR 2025, arXiv:2410.20186): formalized the problem as a two-sample test; MMD tests with a Hamming/string kernel hit median 77.4% power with ~10 samples/prompt; audited 31 commercial Llama endpoints and found **11 serving distributions different from Meta's released weights**. Code/data: github.com/i-gao/model-equality-testing (1.6M completions, 540 prompts).
- **Prefix-tree statistics MET** (ICASSP 2026, doi:10.1109/icassp55912.2026.11461352): frequency-weighted prefix-tree test statistics, robust to adversarial providers trying to evade detection.
- The one-character test's niche: cheapest per-query cost of this family, at the price of only detecting first-symbol-detectable differences (see Gotchas).

## Gotchas
- One-character probes only detect differences visible in first-symbol distributions; two models that agree on first-symbol statistics everywhere you probe will pass. Use diverse probes and keep the calibration step (steps 6) mandatory, per application.
- The reference model must be genuinely trusted and same-spec (same advertised checkpoint/precision) — an uncalibrated reference turns every precision difference into a false accusation.

## References
- Paper: https://arxiv.org/abs/2612.11470
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.11470
- MET baseline (Gao et al., ICLR 2025): https://github.com/i-gao/model-equality-testing
- Prefix-tree MET (ICASSP 2026): https://doi.org/10.1109/icassp55912.2026.11461352
- Related: `cloud-infrastructure/llm-serving/explanation-llm-api-relay-integrity-measurement.md`, `security-privacy/model-provenance/explanation-are-ai-watermarks-valid.md`
