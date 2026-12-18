---
title: TENET — Executable Contracts for AI-Agent Capability Persistence
diataxis: Explanation
domain: ai-infrastructure
topic: agent-infrastructure
source: 'arXiv: TENET: Executable Contracts for AI-Agent Capability Persistence (arXiv:2612.29296)'
source_url: https://arxiv.org/abs/2612.29296
date: 2026-12-18
keywords:
- knowledge-base
- agent-infrastructure
- ai-infrastructure
- explanations
---
# TENET — Contracts as the Missing Persistence Layer for Agent Capabilities

## Overview
TENET names and attacks the **capability-preservation problem**: agents routinely acquire hard-won working capabilities (a tool sequence that works, a workaround for an API quirk) and then lose them at session end, re-learning them from scratch at cost. TENET is an executable-contract discipline, implemented in the OmniForge framework, that persists such capabilities as policy-governed, machine-checkable artifacts that agents can re-admit or share later.

## Problem Statement
Current agent stacks persist *conversations* and *memories* but not *capabilities*. There is no standard artifact that says "this agent can reliably perform X, under policy P, verified at time T", so capability is trapped in context windows and re-derived repeatedly — wasting tokens, time and budget, and blocking reuse across agents.

## Key Contribution
- Formalization of the capability-preservation problem for autonomous agents.
- **TENET executable contracts** with four primitives: `declare` (a capability exists), `admit` (an agent accepts it under policy), `match` (find contracts relevant to a task), `commit` (execute under the contract's obligations).
- **OmniForge**, a framework that makes contracts runtime objects: policy-governed, verifiable, and shareable across heterogeneous agents.

## Technical Approach
A capability, once demonstrated, is compiled into a contract: preconditions, procedure, obligations and verification checks. At task time, agents `match` against the contract store instead of free-form planning; `admit` binds a contract to an agent only if policy checks pass; `commit` executes and attests the result. Validation covers two scenarios: (1) a single agent across sequential tasks, showing learned capabilities are re-admitted under policy rather than re-learned; (2) multi-agent handoffs, showing selective capability reuse without transferring full conversation context.

## Results
Demonstrations show policy-compliant re-admission of previously learned capabilities across sessions and selective cross-agent reuse in handoff scenarios, cutting redundant re-learning. Evaluation is scenario-based rather than benchmark-scale.

## Relevance to Our Domain
Speaks directly to the KB's agent-infrastructure agenda (skill stores, memory layers, agent platforms): contracts are a stronger persistence unit than prompts or skills because they bundle verification and policy. Worth cross-reading with our memory-layer and agent-identity notes when designing capability registries.

## References
- Paper: https://arxiv.org/abs/2612.29296
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.29296
- Related: explanation-ai-agent-identity-patterns-production.md, explanation-lyco-memory-layer-pgvector-agent-memory.md
