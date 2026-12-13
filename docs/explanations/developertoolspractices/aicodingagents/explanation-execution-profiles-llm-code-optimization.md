---
title: Do Execution Profiles Help LLMs Optimize Code? A Controlled Study with Open-Weight
  Models
diataxis: Explanation
domain: developer-tools-practices
topic: ai-coding-agents
source: 'arXiv: Do Execution Profiles Help LLMs Optimize Code? A Controlled Study
  with Open-Weight (arXiv:2612.06881)'
source_url: https://arxiv.org/abs/2612.06881
date: 2026-12-08
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- explanations
---
# Do Execution Profiles Help LLMs Optimize Code? A Controlled Study with Open-Weight Models

## Overview
LLMs can optimize code by spotting inefficient operations and generating faster alternatives — but does giving them a *profiler's* view of where execution time actually goes help? This paper builds a benchmark and evaluation framework to answer that, using Scalene (a Python performance profiler) as the source of execution profiles, and separating two questions that get conflated in practice: does a profile help a one-shot rewrite, and does an *updated* profile help iterative revision?

## Study Design
- **Models**: six open-weight LLMs — Gemma 4 26B-A4B, Muse Glimmer 30B, Qwen3.8-27B, gpt-oss-20b, Devstral Small 2 24B, GLM-4.7-Flash 30B-A3B (three are MoE with 3–4B active params). All served via Ollama at 4-bit precision (Q4_K_M; MXFP4 for gpt-oss), context 16,384 / max output 8,192 tokens, reasoning disabled or set to lowest level.
- **Tasks**: 20 Python functions, with bottlenecks either **apparent** or **hidden** in the source, and either **single-issue** (one principal optimization target) or **multi-issue** (several interconnected stages). Only stdlib + NumPy allowed, no parallel execution.
- **Conditions (2×2 factorial)**: profiling P0 (source only) vs. P1 (+Scalene line profile) × feedback F0 (independent rewrites, 12 samples) vs. F1 (six-call revision loop, 3 loops) — 7,200 calls total.
- **Loop mechanics**: each rewrite is validated, then timed 7× interleaved against the current best; accepted only if ≥5% faster. Under P1F1 each call also receives a *fresh* Scalene profile of the current best code. Loop-vs-sampling comparisons use equal six-call budgets via the unbiased pass@k estimator.
- **Measures**: correctness tests plus controlled performance measurements (fresh-process timing, 3% drift check).

## Key Results
| Condition | Outcome |
|---|---|
| Original profile, independent rewrite | **No measurable improvement** (hidden hotspots 1.25× but CI 0.81–2.01, p≈0.27) |
| Updated profiles during iterative optimization, hidden bottlenecks | **1.20× speedup** (95% CI 1.08–1.33; leave-one-model/workload-out stays 1.12–1.28×) |
| Hidden **single-issue** workloads with profiles (exploratory) | **1.33×** (CI 1.22–1.43); hidden multi-issue only 1.04× |
| Execution feedback in the loop | **Correctness +11 percentage points** (82% vs 71% at six calls) without measurably improving speed |
| Multi-issue workloads | Lower correctness and smaller speedups across all conditions |

Notable nuances: the profiling gain came mainly from hidden single-issue workloads; two of six models (Qwen3.8, gpt-oss) gained nothing; six of the eight fastest correct rewrites on hidden hotspots came from P1F1 loops at call 2 or later. Feedback's biggest correctness win was visible single-issue (+13.6pp, 82%→95%, p=0.016); repair was hardest on hidden multi-issue, where changing one stage violates downstream invariants.

## Interpretation
Profiling information only pays off when it is **refreshed inside the optimization loop** — a static profile attached to the prompt adds nothing over the code itself. The payoff is concentrated exactly where intuition suggests it should be: bottlenecks that are *hidden* in the source. And multi-issue optimization (several interconnected hot stages) remains the hard regime regardless of profiling.

## Limitations
Benchmark is only 20 standalone Python functions (weak power in four-workload subgroups); all models are 4-bit quantized 20–30B open-weight with minimal/no reasoning — full-precision, reasoning-intensive models and whole programs may behave differently. P1F1 refreshed the profile alongside error/timing feedback, so isolating profile-refreshing alone needs a static-profile ablation.

## Relevance to Our Domain
Actionable for coding-agent harness design: wire the profiler into the revision loop and re-inject updated profiles per iteration; do not spend tokens on a one-shot profile dump. Also a caution that multi-issue optimization workloads are where agent correctness collapses — prioritize evaluation there.

## References
- Paper: https://arxiv.org/abs/2612.06881
- Authors: Nafis Tahmid, Mohammad Sadat Hossain, Rifat Shahriyar
- arXiv: 2612.06881 [cs.SE, cs.PF], submitted 4 Dec 2026
