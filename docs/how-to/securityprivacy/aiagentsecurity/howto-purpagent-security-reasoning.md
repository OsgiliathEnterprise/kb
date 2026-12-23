---
title: 'PurpAgent: Integrating Security Reasoning into Coding Agents'
diataxis: How-to Guide
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: PurpAgent: Integrating Security Reasoning into Coding Agents (arXiv:2612.37651)'
source_url: https://arxiv.org/abs/2612.37651
date: 2026-12-23
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- how-to
---
# PurpAgent — Security Reasoning in Coding Agents

## Overview

PurpAgent Harness adds security reasoning to coding agents without separating functional and security work into unrelated stages. It turns repository evidence into explicit security obligations that guide verification and repair within the original coding trajectory. A companion 27B model is trained to perform both coding and security-review roles.

## Problem Statement

Functionally correct implementations can still contain security vulnerabilities. Adding a security review is useful only if the feedback supports successful repair within a limited execution budget; otherwise functional progress and security progress can diverge.

## Key Contribution

- Introduces PurpAgent Harness, which integrates security reasoning into the coding trajectory.
- Translates repository evidence into explicit security obligations for verification and repair.
- Develops PurpAgent 27B through mutual supervised fine-tuning on synthesized coding and security-review trajectories.
- Equips one model to perform both agent roles natively.

## Technical Approach

At a high level:

1. Inspect repository evidence and derive explicit security obligations.
2. Use those obligations to guide verification and repair in the original coding trajectory.
3. For PurpAgent 27B, apply mutual supervised fine-tuning on synthesized coding and security-review trajectories so one model can act as both coder and security reviewer.
4. Evaluate functional pass rate, joint functional/security pass rate, and robustness under third-party red-teaming.

The abstract does not provide scaffold code or training hyperparameters; implementation details should be taken from the paper.

## Results

- On SusVibes, PurpAgent Harness improves joint functional and security pass rate (**SecPass**) by **2.15–14.52 percentage points** over mini-SWE-agent across seven LLM backends, while generally maintaining or improving functional pass rate (**FuncPass**).
- Within the same harness, PurpAgent 27B reaches **36.56% FuncPass** and **17.74% SecPass**, improving over its base model by **11.29** and **6.99 percentage points**, respectively, and leading comparable-size open-source models on both metrics.
- Third-party red-teaming shows the proportion of Secure Apps increasing from **35.0% to 55.0%** with PurpAgent 27B, indicating improved robustness against adaptive exploitation attempts.

## Relevance to Our Domain

This note is relevant to secure AI-assisted development and agent security. It emphasizes joint functional/security evaluation and repair within the agent trajectory rather than treating security as a separate afterthought.

## References

- Paper: https://arxiv.org/abs/2612.37651
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.37651
