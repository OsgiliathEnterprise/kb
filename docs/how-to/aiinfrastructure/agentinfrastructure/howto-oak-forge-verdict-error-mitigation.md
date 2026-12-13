---
title: 'OAK-Forge: Measuring and Mitigating Verdict Errors in AI-Infrastructure Agents'
diataxis: How-to Guide
domain: ai-infrastructure
topic: agent-infrastructure
source: 'arXiv: OAK-Forge: Measuring and Mitigating Verdict Errors in AI-Infrastructure
  Agents (arXiv:2612.09760)'
source_url: https://arxiv.org/abs/2612.09760
date: 2026-12-08
keywords:
- knowledge-base
- agent-infrastructure
- ai-infrastructure
- how-to
---
# OAK-Forge: Measuring and Mitigating Verdict Errors in AI-Infrastructure Agents

## Overview

AI-infrastructure agents that tune GPU kernels or quantize models live and die by automated verdicts: promote the candidate, ship the artifact. Those verdicts are measurements, and measurements lie — hardware noise, adaptive search, and outright runtime tampering corrupt them. OAK-Forge decomposes the error between measured and target scores into three intervention points and supplies a dependency-free, contract-frozen harness that closes each one, with quantified before/after numbers.

## When to Use This

You run (or review) agentic loops that auto-promote candidates — kernel optimizations, quantization recipes, model configs — based on measured scores. If the promotion decision has real consequences (shipped artifacts, SLAs, security sign-off), treat every verdict as adversarial input.

## The Three Error Channels (N/A/T)

| Channel | Failure mode | OAK-Forge mitigation |
|---|---|---|
| **N** — noise & selection | Idle/load offsets and cross-job timing noise promote no-gain candidates | Same-job interleaved pairing (observation decoupled from judgment) |
| **A** — adaptive reuse | Search adapts to the evaluation split; reusing selection-split scores overstates quality | Paired accuracy gates + budgeted held-out final evaluation |
| **T** — in-process tampering | Candidate patches timers/caches inside the process | Hardened in-process timing + exact offline replay |

## Procedure

1. **Freeze the contract.** Pin evaluator code, metric definitions, and the promotion threshold before any candidate runs; the harness is contract-frozen so verdict logic cannot drift with the search.
2. **Pair within the job.** Measure baseline and candidate alternately *inside the same job* (same-job interleaved pairing) instead of comparing timings across jobs.
3. **Gate on paired accuracy, then pay for held-out truth.** Use paired accuracy gates during search, and reserve a budgeted held-out set for the final promotion decision — never promote on selection-split numbers.
4. **Harden timing in-process.** Assume candidates will patch timers or cache results; instrument defensively.
5. **Replay exactly.** Every promoted verdict must reproduce under exact offline replay against ground truth.
6. **Track per-channel error rates** against ground truth as a regression metric for the harness itself.

## Measured Impact (from the paper)

- Cross-job timing: ~4% idle offset; falsely promotes 11–14% of no-gain kernels under load (26–28% switching). Same-job interleaved pairing: **2.1%** (0.0% after dropping threshold-straddling instances; 0/960 loaded nulls).
- Selection-split reporting overstates quantization accuracy by **0.50 pp** and passes 9/161 invalid submissions; held-out data + a non-inferiority bound: gap down to **0.03 pp**, 0/161 accepted.
- Hash-pinned evaluators alone still accept **20/20** timer-patching and caching kernels — pinning is not runtime hardening.
- Study scale: controlled H20 kernel benchmarks, counterfactual replay of 644 quantization decisions, four-round adversarial tamper suites, 312 live agent runs.
- Once early harness friction was resolved, no measurable delivery degradation in short single-stage live studies.

## Relevance to Our Domain

Our agent-infrastructure coverage is rich in guardrails for *agent text* (output monitors, approval gates) but thin on guardrails for *agent measurements* — yet kernel-tuning and quantization agents promote artifacts on numbers. OAK-Forge gives a concrete, dependency-free harness pattern (pairing, held-out gates, hardened timing, replay) and a sharp lesson: hash-pinning the evaluator does nothing against in-process tampering. Adopt the N/A/T decomposition as a checklist whenever an agent's verdict gates a promotion.

## References

- Paper: https://arxiv.org/abs/2612.09760 — Liu, Guo, Yuan, Zhang, Shen, Wang, Hu (arXiv, Dec 2026)
- Related: reference-benchct-certificate-transparency-for-ml-benchmarks.md (evaluation integrity, model-authority angle)
