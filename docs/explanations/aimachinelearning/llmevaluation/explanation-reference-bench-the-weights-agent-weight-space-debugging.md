---
title: 'Bench the Weights: Can AI Agents Debug Neural Networks?'
diataxis: Explanation
domain: ai-machine-learning
topic: llm-evaluation
source: 'arXiv: Bench the Weights: Can AI Agents Debug Neural Networks? (arXiv:2611.37936)'
source_url: https://arxiv.org/abs/2611.37936
date: 2026-12-01
keywords:
- knowledge-base
- llm-evaluation
- ai-machine-learning
- explanations
---
# Bench the Weights: Can AI Agents Debug Neural Networks?

## Overview

A benchmark for **weight-space programming**: the ability of coding agents to read a pretrained network's weights and edit them directly — no gradients, no retraining. Each problem is a public pretrained network in which a bug-injection agent has planted 2–3 targeted bugs; the solver must recover lost performance by finding and fixing those weight edits. The paper evaluates 19 frontier models in their providers' native harnesses and reports per-model recovery rates, time-scaling behavior, and trajectory-level failure patterns.

## Problem Statement

Weight-space editing is an emerging capability of coding agents (fixing a model by patching tensors instead of retraining), but there was no standardized way to measure it. Existing ML-debugging evaluations assume gradient access or source-code bugs; this benchmark isolates the harder setting where the only interface is the weight tensor itself, with no indication that anything was changed.

## Key Contribution (benchmark spec)

| Property | Value |
|---|---|
| Problems | 42 |
| Networks | public pretrained models, 7 domains, up to 230M parameters |
| Bugs per problem | 2–3 targeted bugs from a bug-injection agent |
| Weight footprint of bugs | ≤ 3% of weights |
| Bug properties | hard to spot, resist simple workarounds, exactly reversible |
| Solver budget (default) | 25 minutes, 50 forward passes on CPU |
| Solver constraints | no gradients, no notification that the network was modified |
| Score | share of lost performance recovered on a hidden test split |

## Results

- **Best agent: GPT-6.2 Astra in Codex** — 80% average recovery; solves 30–31 of 42 problems with ≥75% recovery.
- **Most models** recover between 10% and 38%.
- **Trajectory analysis**: agents usually *locate* the bugs but frequently undo correct edits that have not yet improved the validation score — a premature-revert failure mode distinct from localization failure.
- **Time scaling**: performance increases with budget, e.g. Gemini 4 Neon goes from 25% recovery at 25 minutes to 83% at two hours.
- **Trend**: capability has improved quickly across successive model releases.

## Relevance to Our Domain

- Adds a new axis to agent capability tracking: debugging *model artifacts* rather than source code — relevant to ML-Ops incident response (a model that regressed after a weight-level edit can now be debugged by agents).
- The premature-revert behavior is a concrete, reusable diagnostic for coding-agent trajectory analysis: distinguish "can't find the bug" from "finds it but reverts it."
- The 25-min/50-forward-pass budget makes this benchmark cheap to reproduce locally — useful as a reference workload for agent-harness comparisons (cf. Harness Leverage Ladder).

## References

- Paper: https://arxiv.org/abs/2611.37936
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.37936
