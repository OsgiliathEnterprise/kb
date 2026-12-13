---
title: 'Right Intent, Malicious Action: Intent-Bound Authorization for Model Context
  Protocol Tool Calls'
diataxis: How-to Guide
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: Right Intent, Malicious Action: Intent-Bound Authorization for Model
  Context (arXiv:2612.03586)'
source_url: https://arxiv.org/abs/2612.03586
date: 2026-12-03
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- how-to
---
# Right Intent, Malicious Action: Intent-Bound Authorization for Model Context Protocol Tool Calls

## Overview
This paper attacks a specific gap in MCP (Model Context Protocol) authorization: an LLM agent that follows instructions hidden inside a tool result can **misuse a tool it is legitimately authorized to call**. Standard MCP authz decides at token-issuance time *which tools* a client may call — and never sees the task the user actually asked for. The fix, **SemFW**, binds every tool call to that task: a trusted issuer signs a per-task "passport" listing permitted tools and resources; an MCP proxy rejects any call outside the passport, consults a local "inspector" model about whether in-scope calls still serve the task, and escalates flagged high-risk calls to an authenticated human.

## Problem Statement
Tool-level authorization answers "may this client call tool X?" but not "does calling X *now* serve what the user asked for?". Indirect prompt injection flips a legitimate tool into a weapon: the agent keeps acting within its token's scope, so classic authz cannot see the misuse. Two prior defenses were found to be either too strict (blocking benign work) or too permissive (letting in-scope misuse through).

## Key Contribution
- **Per-task signed passport**: a trusted issuer signs an artifact enumerating the tools and resources permitted *for this specific task*; every call is checked against it at the protocol boundary.
- **SemFW MCP proxy** with three dispositions: reject out-of-passport calls outright; ask a local inspector model whether remaining in-scope calls serve the task; route flagged high-risk calls to an authenticated human.
- **Protocol-level proof**: a Tamarin model proves authenticated issuance, confinement, and approval integrity for an issued passport — and shows that a standard proof-of-possession which does *not* cover the request body lets an observed proof authorize a different call (a concrete design requirement for the passport signature).

## Technical Approach
Deploy SemFW as an MCP proxy between agent and tools. On task start, obtain the signed passport from the trusted issuer. Each tool call is then: (1) checked structurally against the passport (tool + resource scope); (2) if in-scope, evaluated by the local inspector model for task-serving intent; (3) if high-risk, escalated to a human. A key practical ingredient: the proxy tracks **where destination arguments came from** (provenance), which sharply reduces inspector false alarms in multi-step sessions.

## Results
- On a fixed corpus, passport checks stopped **every tested scope and resource escalation**.
- The inspector cut attack success on **in-scope misuse from 100% to at most 4.2%** while passing **85.3–88.2%** of benign calls.
- In multi-step AgentDojo sessions, the Gemma inspector's false-alarm rate fell from **32.4% to 6.9%** once destination-argument provenance was tracked.

## Relevance to Our Domain
Directly actionable defense for the KB's **AI agent security** and **MCP** topics. It complements (does not replace) model-level injection defenses by moving part of the check to the *protocol boundary*, where it is inspectable and provable. The passport + inspector + human-escalation pattern is a reusable blueprint for any MCP deployment, and the Tamarin finding about proof-of-possession scope is a concrete checklist item for anyone designing tool-call authentication.

## References
- Paper: https://arxiv.org/abs/2612.03586
- Code, data, and Tamarin models: https://github.com/instabaines/semantic-firewall-mcp
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.03586
