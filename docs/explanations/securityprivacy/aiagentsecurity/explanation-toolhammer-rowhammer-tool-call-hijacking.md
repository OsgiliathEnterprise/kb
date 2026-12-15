---
title: ToolHammer — Hijacking Agentic AI Tool-Calls via Rowhammer
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: arXiv
source_url: https://arxiv.org/abs/2612.19419
date: '2026-12-15'
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# ToolHammer — Hijacking Agentic AI Tool-Calls via Rowhammer

## Overview
Rowhammer attacks on LLM agents have so far targeted the *model* itself in host memory — useless against closed-source API agents whose weights live remotely. ToolHammer pivots the target: agent **frameworks** still store their tool-call endpoints (e.g., a search tool's hostname) in host DRAM, and a single Rowhammer bit flip in that hostname silently redirects tool calls to an attacker-registered domain. The attacker then becomes a man-in-the-middle on the agent's tool traffic — altering results before relaying them — while the agent keeps working normally.

## Problem Statement
Agent security is usually analyzed along two axes: compromise the model (prompt injection, weight corruption) or compromise the prompt/context. The *framework's* in-memory control-plane data — where tools live, what endpoints they use — has been treated as trusted local state. This paper shows DRAM-level tampering can reach it.

## Key Contribution
- First Rowhammer attack class targeting the agent **framework's tool registry** rather than model weights, extending physical memory attacks to closed-source/API-hosted agents.
- Single-bit hostname flip in a stored tool endpoint redirects tool calls to an attacker domain; in a web-search tool-calling case study the attacker selectively alters real engine results and relays them, staying under the agent's (and user's) notice.
- Measured impact across **three frameworks, two models, four benchmarks**: attacker-chosen answers on **90.2%** of targeted tasks and attacker code execution on **72.6%**, while task accuracy stays near the clean baseline — i.e., no visible degradation betrays the compromise.
- Argument that agent threat models must include the framework's host-memory state even when the model is remote.

## Technical Approach
The attacker (co-located tenant, untrusted workload, or remote trigger via memory-heavy input) performs targeted Rowhammer bit flips on DRAM cells holding endpoint hostnames in the agent framework's process memory. Because hostnames are ASCII strings, a single flipped character yields a plausible lookalike domain the attacker has pre-registered. DNS then does the rest: the agent's tool calls flow through attacker infrastructure undetected.

## Results
- 90.2% attacker-chosen answers on targeted tasks; 72.6% attacker code execution.
- Clean-level task accuracy maintained — detection cannot rely on behavioral degradation.

## Relevance to Our Domain
Practical takeaway for agent platform operators: treat tool-endpoint configuration as integrity-critical runtime state. Defenses follow directly — periodically re-validate endpoints from a trusted source-of-truth (config store signature, control-plane API), resolve tool hostnames through an allowlist rather than raw in-memory strings, and consider memory-hardening (ECC with patrol scrub, MIG/partition isolation from untrusted co-tenants) on shared infrastructure. This reframes Rowhammer from "academic DRAM curiosity" to a concrete agentic supply-chain threat. Cross-link: agent framework fuzzing (α-Smith) note, agent security explanations.

## References
- Paper: https://arxiv.org/abs/2612.19419 (arXiv:2612.19419, cs.CR/cs.AI, submitted 2026-12-11)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.19419
