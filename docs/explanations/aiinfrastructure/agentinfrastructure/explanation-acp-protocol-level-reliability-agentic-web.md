---
title: Reliability Must Be A Protocol-Level Requirement of the Agentic Web
diataxis: Explanation
domain: ai-infrastructure
topic: agent-infrastructure
source: 'arXiv: Reliability Must Be A Protocol-Level Requirement of the Agentic Web
  (arXiv:2612.16953)'
source_url: https://arxiv.org/abs/2612.16953
date: 2026-12-11
keywords:
- knowledge-base
- agent-infrastructure
- ai-infrastructure
- explanations
---
# Reliability Must Be A Protocol-Level Requirement of the Agentic Web

## Overview
A position paper with a proof-of-concept behind it: the **Agentic Web** (LLM agents coordinating over standardized APIs like MCP and A2A) has a reliability requirement that today's protocols simply do not meet. The failure mode is named precisely: **false commitments** — an agent confidently commits an incorrect answer after receiving a *semantically corrupted* tool response that **passes transport-layer validation intact**. Because the corruption is invisible to the protocol, the paper's core claim is that **output verification must live at the protocol level, independent of model intelligence**.

## Why Stateless Protocols Cannot Prevent This
Prevailing agent communication protocols use **stateless request-response interaction models**. Transport-layer checks guarantee the bytes arrived; nothing checks that the *meaning* survived. A corrupted-but-well-formed tool result flows straight into the agent's context, and the model — being a model — commits to an answer built on garbage. More intelligence does not fix this: there is nothing in the signal telling even a perfect model that the payload is semantically wrong.

## The ACP Proof-of-Concept
The authors implement the **Agent Contract Protocol (ACP)**, a session-layer protocol built on three primitives:
1. **Persistent context handles** — sessions carry state, so responses are tied to the request context they belong to.
2. **Structured error signaling** — corruption/anomalies become explicit protocol events, not silent payloads.
3. **Deterministic task bounds** — the protocol, not the model, constrains what counts as a finished, committable task.

## Experimental Design and Results
ACP vs MCP on four published benchmarks — **APPS** (code generation), **InterCode-Spider** (multi-turn SQL), **SWE-bench Verified** (software engineering), **TravelPlanner** (constrained planning) — with **controlled semantic noise injection at the tool-output level**, ε ∈ [0.0–0.6]:

- **ACP: false-commitment rate (FCR) = 0.000** across all benchmarks and noise levels — no committed output ever fails the execution oracle.
- **MCP: FCR = 0.27–1.00** depending on task difficulty — **even at zero injected noise**, i.e. the baseline is already committing failures before any adversarial corruption.
- Holds across three model families: **GPT-4o-mini (OpenAI), Claude Haiku 4.5 (Anthropic), Gemini 2.5 Flash (Google)**.

The conclusion the authors draw: the reliability gap is **structural, not capability-dependent**. And the protocol does not tax capability — more capable models achieve *higher* task completion rates under ACP, so the protocol **channels** capability rather than suppressing it.

## Relevance to Our Domain
- Speaks directly to our **MCP deployment notes** (Docker MCP gateway, agent platforms): transport validation ≠ semantic integrity; treat tool responses as untrusted input even from your own infrastructure.
- FCR (false commitment rate) measured against an execution oracle is a concrete, adoptable metric for evaluating any agent orchestration stack — complements task-success metrics which conflate model error with protocol error.
- The zero-noise MCP FCR of 0.27–1.00 is the provocative number to remember: a quarter to all of MCP's committed outputs failed the oracle on these tasks *without* any injected corruption.
- Cross-family invariance is the right way to argue "this is a protocol bug, not a model bug" — a template for our own reliability claims.

## References
- Paper: https://arxiv.org/abs/2612.16953 (cs.AI, cs.CL, cs.DL, cs.ET, cs.LG, cs.SE) — 25 pages, 18 figures, 11 tables, log traces in appendix
- Related in vault: `ai-infrastructure/agent-infrastructure/explanation-typed-plans-lightweight-judges-tool-calling.md`, `developer-tools-practices/mcp/` topic
