---
title: AIRun — How to Evolve MCP Tools from Production Agent Failures
diataxis: How-to Guide
domain: developer-tools-practices
topic: mcp
source: 'arXiv: AIRun: A Production Framework for Failure-Driven MCP Tool Evolution
  (arXiv:2612.21382)'
source_url: https://arxiv.org/abs/2612.21382
date: 2026-12-15
keywords:
- knowledge-base
- mcp
- developer-tools-practices
- how-to
---
# How to Evolve MCP Tools from Production Agent Failures (the AIRun Loop)

## Overview

AIRun (Apsunde, Wali, Son & Malipeddy, Dec 2026) is eBay's production MCP server exposing observability over its messaging infrastructure, consumed by an LLM incident-investigation agent used by on-call engineers. Six months of operation produced something rare: documented, quantified evidence of *agent-specific* failure modes in MCP tool use, and a repeatable engineering loop that fixed them. Use this note as a procedure when your MCP tool suite underperforms in front of an agent.

## Why This Is Different from Normal API Hardening

Failures that never appear in human-facing workflows surface with agents: calls that omit critical query constraints, misread ambiguous schema descriptions, or fail silently on timeout. Human users notice; agents do not.

## Procedure

Repeat the loop — **instrument → observe → diagnose → remediate → verify** — each time a new failure class surfaces. The authors' five deployment milestones:

1. **Instrument tool use for agent visibility.** Log every agent call with enough context (arguments, outcomes, timings) to reconstruct what the agent actually did. Without this, nothing below is possible.
2. **Catalog recurring failures by root cause.** Don't fix incidents one by one — classify them. AIRun documented 89 failures over 1,200+ production queries; the dominant class was partition-filter omission (the agent forgetting a required query constraint).
3. **Evolve tool descriptions with anti-pattern examples.** Treat the MCP tool schema/description as the contract. Add explicit counter-examples of wrong usage next to the correct ones; ambiguity in schema text is a root cause, not a nuisance.
4. **Introduce asynchronous execution for long-running queries.** Agents handle timeouts badly and fail silently. Long observability queries should return a handle and complete out-of-band.
5. **Reduce token overhead as the suite grows.** Tool descriptions compete with the agent's context budget; prune once the suite scales.

Milestones 1–3 are universal; 4–5 address deployment-specific constraints.

## Measured Outcome

- Execution success: **60% → 85%** over a structured Jan–Mar 2026 measurement window.
- Partition-filter omission: **75% → 5%**.
- A December 2026 gateway-log snapshot: **93.6%** call success across 1,446 calls from 21 engineer accounts — evidence the gains persist.

## Verification

After each remediation, re-run the affected failure class against logged production traffic before declaring it fixed (the "verify" step is what keeps the loop from regressing).

## References

- Paper: https://arxiv.org/abs/2612.21382
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.21382?fields=citationCount,year
