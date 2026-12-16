---
title: Beyond Stateless Composition — Measurement Illusions in LLM Code Generation
  for Stateful PLC Control
diataxis: Explanation
domain: software-engineering
topic: ai-assisted-dev
source: 'arXiv: Beyond Stateless Composition: Disentangling Interface Compliance and
  Stateful Transfer in Cyclic Control Code Generation (arXiv:2612.24976)'
source_url: https://arxiv.org/abs/2612.24976
date: 2026-12-16
keywords:
- knowledge-base
- ai-assisted-dev
- software-engineering
- explanations
---
# Beyond Stateless Composition — Measurement Illusions in LLM Code Generation for Stateful PLC Control

## Overview
Evaluating 29 model/post-training/serving configurations on 1,150 Structured Text (IEC 61131-3 PLC) tasks executed over 743,687 native scan cycles, this paper exposes two *measurement illusions* that inflate executable-code benchmark scores whenever the target code is stateful: harness entry-point mismatches that zero out correct logic, and task-count pooling that hides catastrophic stateful-composition failures behind strong aggregate numbers.

## Problem Statement
Code benchmarks implicitly assume stateless function semantics: call entry symbol, check output. PLC programs instead run deterministic 10 ms scan loops where latched state carries interlocks, retry counters, and safety lockouts across cycles. Benchmarks built for LeetCode-style tasks mis-measure model competence on this class of safety-critical software in two distinct ways.

## Key Contribution
- **Illusion 1 — interface compliance masquerading as logic failure**: rigid entry-symbol matching produces zero-score compile failures even when the stateful logic is intact. Merely binding the harness caller to the model's declared block symbol — *zero code edits* — lifts GLM-5.3-FP8 from 47.3% to 97.3% and Kimi-K2.7-Code from 0.7% to 74.0% on stateful fault recovery. Scores were measuring naming, not reasoning.
- **Illusion 2 — the compositional mirage**: matched full-parameter 7B post-training (execution-reward policy optimization + privileged-reference self-distillation, "PLC-RL") surges from 66.8% → 91.0% across 1,000 tasks composing 55 unseen primitive pairs, yet collapses to **2.8%** on 150 *stateful recovery* tasks — failure modes: cross-scan latch resets and premature lockout exits. Naive task-count pooling still ranked PLC-RL (79.5%) above Qwen3.8-27B (77.5%), obscuring an 82.6% vs 2.8% stateful gap.
- **Disentangled evaluation design**: separates interface compliance (does the harness bind correctly?) from stateful transfer (does latched behavior survive multi-scan composition?), reporting both instead of a pooled aggregate.

## Technical Approach
Native scan-cycle execution (not unit-test mocking) makes latch semantics observable: a candidate program runs for thousands of cycles with injected faults, and correctness is scored on cross-scan invariants — interlocks never spuriously clear, lockouts persist until properly reset. Post-training uses execution rewards from this harness plus privileged-reference self-distillation, which explains why RL optimizes composition *without* statefulness: the reward never punished cross-scan violations in the training task mix.

## Results
- Harness-binding fix alone: up to +73.3 points, proving a large fraction of "failures" were harness artifacts.
- Stateful gap after RL: 91.0% compositional pair success vs 2.8% stateful recovery — competence does not transfer across the stateless/stateful boundary.

## Relevance to Our Domain
A cautionary tale for the KB's AI-assisted-dev evaluation notes (SWE-Bench Pro V2, SWE-Gate, "Do AI-Generated Tests Verify Anything?"): executable benchmarks can be *systematically* wrong in ways that favor over-trained models. Two transferable audits for any agent code-eval: (1) confirm low scores aren't interface-binding artifacts before crediting/blaming the model; (2) stratify aggregates by statefulness/persistence requirements — pooled task counts hide the safety-critical tail. Relevant wherever codegen agents touch persistent-state systems: infrastructure operators, device firmware, workflow engines.

## References
- Paper: https://arxiv.org/abs/2612.24976
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.24976
- Related: IEC 61131-3 Structured Text, SWE-Gate (review-constraint compliance), Exec-bench harness methodology
