---
title: A General-Purpose Policy and Enforcement Layer for Secure Agent Tool Calls
diataxis: How-to Guide
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: A General-Purpose Policy and Enforcement Layer for Secure Agent Tool
  Calls (arXiv:2612.05202)'
source_url: https://arxiv.org/abs/2612.05202
date: 2026-12-03
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- how-to
---
# A General-Purpose Policy and Enforcement Layer for Secure Agent Tool Calls

## Overview
Lee, Han & Takahashi (arXiv:2612.05202, submitted 2026-12-03) propose a deployment-level pattern for securing agent tool calls: a **general-purpose policy** plus an **enforcement layer** placed on the path from the agent to the environment. Every tool call gets a decision — reject, approve, or redact — *before* it can change anything. The design is deliberately not tied to any model, benchmark, or deployment: organizations adopt it as a baseline and specialize the rules to their own environment and accepted risk.

## Problem Statement
An agent acts through tool calls that change the environment. For a secure deployment, each call needs a decision **before** side effects happen. Existing defenses are typically coupled to a specific model, benchmark suite, or deployment — so there is no reusable baseline an organization can stand up first and tune later.

## How to Build It
The paper's procedure has five steps:

1. **Group tools by effect.** Classify every tool in the environment by the kind of change it produces (its *effect*), not by its name or provider. Effect grouping is what makes rules portable across tools and deployments.
2. **Write one rule per tool under its effect.** Rules are expressed for each (tool, effect) pair. This is a least-privilege structure: the policy surface stays small because effects, not tools, define the categories.
3. **Decide from three inputs.** For each call, the policy evaluates the **call itself**, the **user task**, and the **conversation** so far, and returns one of three decisions: *reject*, *approve*, or *redact* (strip sensitive content rather than block outright).
4. **Enforce before mutation.** The enforcement layer sits on the agent→environment path and applies the decision before the call can change the environment. Enforcement is what makes the policy binding rather than advisory.
5. **Adopt as baseline, then specialize.** Because the layer is model- and benchmark-agnostic, an organization (or a benchmark) adopts it unchanged first, then specializes rules for its own tool surface and risk tolerance.

## Validating It: Case Studies on Two Benchmarks
The authors apply the same policy + enforcement to two existing benchmarks with different tools and environments — **AgentDojo** and **AgentThreatBench** — comparing utility and security with enforcement off (baseline) versus on:

- Security rises on both benchmarks, and the rise is largest where the enforcement-off baseline was weakest.
- Utility remains, rises, or falls depending on the model and task — enforcement is not uniformly free, but it is not uniformly costly either.
- On AgentDojo the layer additionally reports its own **false allow rate (FAR)** and **false deny rate (FDR)** for tool calls, alongside utility and security — call-level precision/recall metrics that let operators tune the reject/approve threshold explicitly.

## Relevance to Our Domain
This is a concrete governance pattern that complements sandboxing and containment approaches: instead of isolating the environment, it governs the *decision point* where an agent's intent becomes a side effect. Effect-based tool grouping is directly applicable to MCP-style tool surfaces, where hundreds of tools from many providers make per-tool rule authoring intractable but per-effect rules are manageable. The FAR/FDR framing gives DevSecOps teams a measurable dial for "how much legitimate work do we break to block attacks," and the adopt-then-specialize stance lowers the barrier to standing up a baseline before perfecting it.

## References
- Paper: https://arxiv.org/abs/2612.05202
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.05202
