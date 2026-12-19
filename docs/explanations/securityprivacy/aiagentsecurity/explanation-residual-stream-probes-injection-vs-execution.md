---
title: Separating Injection Presence from Executor Compromise in Residual-Stream Probes
  of Multi-Agent LLM Pipelines
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: Separating Injection Presence from Executor Compromise in Residual-Stream
  Probes (arXiv:2612.04649)'
source_url: https://arxiv.org/abs/2612.04649
date: 2026-12-06
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# Separating Injection Presence from Executor Compromise in Residual-Stream Probes of Multi-Agent LLM Pipelines

## Overview
Indirect prompt injections can enter one agent's context and propagate through a multi-agent pipeline until some executor makes an unauthorized tool call. This paper decomposes the attack into three distinct phases — **presence, propagation, execution** — and shows empirically that they can be decoupled: an internal-state probe that reliably *detects* an injection is a poor predictor of whether the injection will actually be *executed*.

## Problem Statement
Existing attack-success metrics conflate the three phases, so a monitor that "detects injections" gets credit for a security property it doesn't provide. If defenses are built on presence detection, they may misallocate effort: most injected documents never reach execution, and the factors that govern execution are largely outside the model's activations.

## Key Contribution
- A **factorial experiment** on Qwen3-32B in a planner→worker→executor pipeline with a simulated tool: 108 injected trajectories from 27 documents plus matched clean controls.
- **Propagation ≠ execution**: adding a third delegation hop cuts execution roughly threefold without diminishing propagation — the injection keeps spreading while becoming far less likely to trigger a tool call.
- **Remote detection**: the executor never sees the injected document, yet a supervised residual-stream probe at the executor detects injections at AUROC 0.91–0.94 (degrading with delegation depth) — injection information survives delegation inside activations.
- **Detection ≠ prediction**: design factors alone predict which propagated injections get executed (AUROC 0.898); adding the probe's signal barely helps (0.914). A 1,296-trajectory stress test across Qwen3-32B, Qwen3.5-27B, Qwen3.5-9B confirms greater delegation depth and removal of authority cues lower execution in every model; how much beyond-condition information activations carry varies by model.

## Technical Approach
Supervised probes trained on executor residual-stream activations, evaluated with AUROC against ground-truth injection presence and against actual unauthorized tool-call outcomes; factorial manipulation of pipeline depth and authority cues in prompts.

## Relevance to Our Domain
Direct guidance for deploying internal-state monitors on our agent pipelines: evaluate probes on their ability to predict *unauthorized actions*, not injection detection — a probe that nails presence can still be nearly useless at predicting compromise, while cheap architectural controls (delegation depth, authority cues) dominate execution risk. Supports the defense-in-depth position in this topic: monitors complement, and must not replace, structural mitigations.

## References
- Paper: https://arxiv.org/abs/2612.04649
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.04649
