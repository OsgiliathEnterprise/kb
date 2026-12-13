---
title: 'Watching the Forward Pass: Planted Sparse Payloads under Weight Audits, Excision
  and a Runtime Activation Monitor in Small Language Models'
diataxis: Explanation
domain: security-privacy
topic: model-provenance
source: 'arXiv: Watching the Forward Pass: Planted Sparse Payloads under Weight Audits,
  Excision (arXiv:2612.07314)'
source_url: https://arxiv.org/abs/2612.07314
date: 2026-12-04
keywords:
- knowledge-base
- model-provenance
- security-privacy
- explanations
---
# Watching the Forward Pass: Planted Sparse Payloads under Weight Audits, Excision and a Runtime Activation Monitor in Small Language Models

## Overview

How well do today's proposed backdoor defenses for LLM weight files actually work? This exploratory study plants a minimal, inert trigger→marker payload — **10 feed-forward neurons** — into three small language models, then runs three previously published defenses against them, with matched random edits and the unedited model as controls. The result is a sobering calibration: two of the three defenses substantially fail at their advertised job, and only a runtime activation monitor reliably fires.

## Threat Model

- Models: **Qwen3-0.6B, Qwen2.5-0.5B, SmolLM2-360M**.
- A **static detector** learns per-neuron scores from a checkpoint file plus a benign corpus and flags "suspicious" neurons; **excision** deletes flagged neurons; a **runtime monitor** compares observed per-neuron activation traces against a benign envelope.
- 54 payloads survived the authors' accept rules. The study is explicitly exploratory (pre-registered analysis rules, but power set before the payload sweep was seen; all 290 cells pre-specified).

## Findings Per Defense

**Static weight-corpus detector — unreliable.** The payload's excess flag rate over matched random edits exceeded 0.5 in only **5 of 40 adequately powered tests**. Worse, the same threshold flags **95–227 neurons** even in the clean, unedited model — the signal-to-noise ratio makes "this neuron is a payload" claims untenable.

**Excision — no effect.** Of 31 payload-bearing checkpoints where the detector was allowed to act, excision disabled the payload **0 times** (95 % upper bound: 0.11). The mechanism exists — for every payload there *is* a single neuron whose deletion disables it — but the detector consistently excises the **wrong** neurons.

**Runtime activation monitor — the only defender that works.** At one alert per 1,000 generated tokens, it alerts **before the first marker token in 0.97–1.00 of accept contexts** (control: 0.03–0.07), meeting the pre-declared rule in **4 of 6** model × rate cells. Costs and gaps: **9–12 % of benign context windows also alert**, no threshold achieves both high trigger recall and zero benign alerts, and **trigger specificity is untested** (other inputs reaching the payload may also alert).

## Key Insight

The three defenses **use different information and are not interchangeable**: static analysis of weight files cannot localize a 10-neuron payload, deletion inherits that mislocalization, and runtime activation statistics are where the separable signal lives — at the price of false positives. For model-provenance workflows, this argues for runtime monitoring as the load-bearing defense, with weight audits treated as weak evidence.

## Relevance to Our Domain

Model supply-chain and provenance coverage in the KB needs realistic capability estimates for weight-audit tooling. This paper supplies negative results that are just as actionable as positive ones: don't build release gates that trust static neuron scoring for tiny backdoors.

## References

- Paper: https://arxiv.org/abs/2612.07314
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.07314?fields=title,citationCount,year
