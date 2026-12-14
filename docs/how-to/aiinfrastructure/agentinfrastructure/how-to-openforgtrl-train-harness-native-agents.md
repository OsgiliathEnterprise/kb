---
title: 'OpenForgeRL: Training Harness-Native Agents End-to-End with Reinforcement
  Learning'
diataxis: How-to Guide
domain: ai-infrastructure
topic: agent-infrastructure
source: arXiv
source_url: https://arxiv.org/abs/2607.21557
date: 2026-07-23
keywords:
- knowledge-base
- agent-infrastructure
- ai-infrastructure
- how-to
---
# OpenForgeRL: Train Harness-Native Agents in Any Environment

## Overview

OpenForgeRL is an open-source framework that enables end-to-end training of AI agents that operate within complex inference harnesses — such as Claude Code, Codex, and OpenClaw — using standard reinforcement learning stacks. Modern agents depend on elaborate tool-use harnesses for multi-turn reasoning and external system access, but these harnesses are notoriously difficult to train because their stateful, multi-process nature doesn't map cleanly onto conventional SFT/RL pipelines. OpenForgeRL bridges this gap by decoupling training from inference through a lightweight proxy and a Kubernetes-based orchestrator.

## Problem Statement

Current open-source RL training infrastructure (e.g., veRL) cannot natively express the stateful, multi-process inference that real-world agent harnesses perform. This means researchers and practitioners have had to either:

- Train agents *outside* their actual deployment harness (creating a train/deploy mismatch)
- Build custom training loops for each harness (high engineering overhead)
- Rely on proprietary closed-source training pipelines (limited reproducibility)

The core issue is that agent harnesses manage tool calls, conversation state, and external system interactions across multiple processes — none of which fit into a standard "prompt in, completion out" RL paradigm.

## Key Contribution

- **Decoupled training architecture**: A lightweight proxy intercepts the harness's model calls and records them as training data, while a Kubernetes orchestrator runs each RL rollout in an isolated container
- **Harness-agnostic design**: Works with any inference harness (tool-based agents, GUI browser agents, computer-use agents) and any environment
- **Validated across diverse settings**: Demonstrated on ClawEval, QwenClawBench, OSWorld-Verified, Online-Mind2Web, and WebVoyager benchmarks
- **Behavioral analysis**: Systematic study of how different harness choices (ZeroClaw, OpenClaw, Codex) and RL training shape agent capabilities like self-verification, tool coverage, and multi-step planning

## Technical Approach

The framework consists of two main components:

1. **Lightweight Proxy Layer**: Sits between the agent harness and the model, serving model calls while simultaneously recording the full interaction trace (prompts, tool calls, responses, rewards) as RL training data. This proxy translates harness-specific stateful interactions into the standard format expected by RL frameworks like veRL.

2. **Kubernetes Orchestrator**: Runs each RL rollout in its own remote container, providing isolation and scalability. Each container hosts a complete harness environment, allowing parallel training across hundreds to thousands of tasks simultaneously.

The training loop works as follows: the proxy records interactions → training data is fed to the RL codebase → policy updates are pushed back to the model → the improved model runs in the next rollout cycle.

## Results

| Benchmark | Metric | Score |
|-----------|--------|-------|
| ClawEval | pass^3 | 31.7 |
| ClawEval | pass@3 | 55.9 |
| QwenClawBench | score | 33.7 |
| OSWorld-Verified | score | 37.7 |
| Online-Mind2Web | score | 63.0 |
| WebVoyager | score | 72.3 |

Key qualitative findings: RL training improves agentic reliability (self-verification, tool coverage, multi-step plan completion), but critical abilities like error recovery remain weak. Some harnesses are substantially harder to learn than others, suggesting that harness design itself influences trainability.

## Relevance to Our Domain

This paper is directly relevant to agent infrastructure because it provides a concrete, open-source solution to one of the hardest problems in the agent ecosystem: training agents that actually work in real deployment environments. The decoupled proxy architecture is a pattern that could be adapted for any agent framework. The finding that RL improves reliability but not error recovery is a valuable diagnostic for anyone building production agent systems.

## References

- Paper: https://arxiv.org/abs/2607.21557
- PDF: https://arxiv.org/pdf/2607.21557
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2607.21557
