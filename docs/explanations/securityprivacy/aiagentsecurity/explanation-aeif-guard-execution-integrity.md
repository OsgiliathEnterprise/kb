---
title: Who Guards the Guard? AEIF — Measuring Whether Agent Guardrails Are Actually
  Enforced
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: arXiv
source_url: https://arxiv.org/abs/2612.22175
date: 2026-12-15
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# Who Guards the Guard? AEIF — Measuring Whether Agent Guardrails Are Actually Enforced

## Overview
Coding agents are routinely wrapped in guardrail stacks (permission gates, secret scanners, prompt filters, egress controls), but the question this paper raises is embarrassingly basic: is the guardrail code itself executed on every relevant operation? The authors propose AEIF (Agent Execution Integrity Framework), which evaluates guardrails not by their advertised policy language but by their *execution integrity*, and then runs the first large cross-product evaluation: 7 agent runtimes × 8 guardrail stacks (5 open-source, 3 commercial) against a battery of 85 attacks.

## Problem Statement
Guardrail effectiveness studies usually test "can the model be jailbroken?" That conflates model-level robustness with system-level enforcement. A perfectly good guardrail policy is worthless if a code path can bypass the hook that invokes it — for instance, a tool call that never passes through the interception point. No prior framework measured *where and how reliably* guard logic runs inside agent runtimes.

## Key Contributions
- **AEIF, a four-dimension execution-integrity metric**: coverage (does every sensitive operation hit the guard?), durability (does enforcement survive the whole session lifecycle?), resilience (does enforcement hold under adversarial pressure?), and verifiability (can an auditor confirm enforcement happened?).
- **The first cross-product evaluation** of agent runtimes against both open-source and commercial guardrail stacks, using 85 attacks.
- **Empirical evidence that placement beats quality**: bypass rates across stacks range from 0 % to 97.6 %, and the variation correlates far more with *where the guard is wired into the runtime* than with how sophisticated the guard itself is.

## Technical Approach
AEIF instruments the runtime/guard boundary and treats each of the 85 attacks as a probe that should be intercepted at a specific enforcement point. For each (runtime, stack) cell of the matrix, the framework records misses per dimension — e.g. operations that complete without ever invoking the guard hook (coverage failure) or guards whose enforcement silently stops after a state transition (durability failure). The aggregate produces per-dimension integrity scores rather than a single pass/fail.

## Results
- **No guardrail stack passes all four AEIF dimensions** on every runtime tested.
- Bypass rates vary from **0 % to 97.6 %** depending on the runtime/stack combination — the same guard behaves radically differently depending on the runtime it is bolted into.
- The dominant predictor of enforcement quality is guard placement in the execution path, not the guard's internal policy quality.

## Relevance to Our Domain
For anyone building DevSecOps pipelines around coding agents, this is a design rule, not just a benchmark: enforcement must sit at choke points that *no* operation can route around (tool-call dispatcher, exec boundary), and must be auditable at runtime. "We installed a guardrail package" is not a security posture — AEIF gives concrete vocabulary (coverage, durability, resilience, verifiability) for writing one.

## References
- Paper: https://arxiv.org/abs/2612.22175
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.22175
