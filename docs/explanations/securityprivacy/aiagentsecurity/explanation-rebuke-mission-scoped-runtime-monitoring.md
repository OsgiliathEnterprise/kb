---
title: 'Hercules'' Rebuke: Mission-Scoped Runtime Monitoring for LLM Agents'
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: Hercules'' Rebuke: Mission-Scoped Runtime Monitoring for LLM Agents
  (arXiv:2612.28020)'
source_url: https://arxiv.org/abs/2612.28020
date: 2026-12-18
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# Hercules' Rebuke — Mission-Scoped Runtime Monitoring for LLM Agents

## Overview
Rebuke reframes prompt injection as an **authorization problem** rather than a content-filtering problem. An agent's tool permissions say what it *can* do; the user's task says what it *should* do for this specific request. Attackers exploit the gap between the two: they never bypass a permission, they just supply values (recipients, URLs, targets) via untrusted content that the agent was forced to read. Rebuke closes that gap at runtime with a task-scoped authorization monitor that lets untrusted data fill in task parameters without ever expanding what the agent is allowed to do.

## Problem Statement
User requests are underspecified — "email the invoice to the client" leaves the recipient address unspecified, so the agent must fetch it from external, potentially attacker-controlled content. Classic defenses either filter text (brittle) or gate tool calls on permissions (which the attacker never violates, because emailing *is* an authorized action). What is missing is enforcement of **task-specific intent**, not capabilities.

## Key Contribution
- A runtime monitor that captures user-stated constraints in a per-task **mission file** before execution begins.
- Explicit constraints are enforced by **deterministic value matching** (no LLM judge in the enforcement loop).
- Unspecified parameters are surfaced to the user for approval; crucially, approving a concrete value **admits that value without expanding any authorization rule** — the separation of "what is allowed" from "what untrusted content observed" is the core design invariant.
- Evaluation on three agent-security benchmarks: AgentDojo, Janus, and Progent.

## Technical Approach
The monitor sits between the agent's action proposal and execution. For each proposed action it checks parameters against the mission file: values the user pinned must match exactly; values the user left open trigger an approval prompt that is purely value-scoped. Because approvals never mutate the rule set, an injected instruction that "reinterprets" task context cannot launder itself into new permissions. The design deliberately keeps the deterministic matching path LLM-free, so the monitor itself is not persuadable.

## Results
- AgentDojo: explicit constraints alone stop **84 of 185 attacks** with zero user interaction; with a simulated careful user approving values, **154 attacks** stopped.
- Progent (undefended traces): Rebuke stops **176 of 195 attacks** while blocking only 6 of 52 clean tasks; Progent's own live defense stops 151 attacks but fails 20 clean tasks.
- Janus (live deployment): **no attack succeeds in any run** under the alignment-aware user model.

## Relevance to Our Domain
This is a concrete, deployable instance of the "separate observation from authorization" principle that recurs across our agent-security notes ([[explanation-safeserve-introspective-serving-ipi-firewall]], [[explanation-tame-contract-bounded-agent-governance]], [[how-to-sara-separating-action-induction-from-runtime-authorization]]). For platform operators it suggests a cheap first line of defense: a mission file plus deterministic parameter matching is simpler than a guardrail model and avoids the monitor-persuasion failure modes documented in [[explanation-evasionbench-instrumental-monitor-evasion]]. The AgentDojo/Progent numbers are directly comparable to other defenses evaluated on those suites.

## References
- Paper: https://arxiv.org/abs/2612.28020
- AgentDojo benchmark (ETH Zurich SPY Lab): https://arxiv.org/abs/2406.13352
- Progent (provenance-gated agent programming): https://github.com/sunblaze-ucb/progent
