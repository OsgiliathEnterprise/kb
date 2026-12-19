---
title: CapProof — Proof-Carrying Authorization against Authority Laundering in Tool-Using
  Agents
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: arXiv
source_url: https://arxiv.org/abs/2612.28569
date: 2026-12-19
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# CapProof: Proof-Carrying Authorization for Stateful Tool-Using Agents

## Overview
Zheng et al. (Dec 2026) name and formalize a failure mode they call **authority laundering** — when attacker-influenced content (documents, tool outputs, agent memory, delegations, metadata) gets treated as persistent, transferable, or replayable permission to take side effects — and present CapProof, an authorization layer that makes every side effect provably traceable back to a structured, attenuated grant.

## Problem Statement
Tool-using agents mix attacker-controlled context with live credentials (send messages, modify files, invoke commands). Prompt-level defenses cannot stop an attacker from laundering a *mention* of permission into *actual* permission. The missing piece: a system-level guarantee that authority is rooted in an explicit grant, weakened monotonically along delegation/derivation chains, and never replayed.

## Key Contribution
- Definition of authority laundering as a distinct authorization failure class for stateful agents.
- CapProof architecture: the agent and the proof synthesizer are both **untrusted**; a deterministic verifier checks that (a) authority traces to a structured grant, (b) it was attenuated only via typed transitions, and (c) it is bound to the canonical action. A durable ledger then reserves a matching capability and issues a sink-checked `ExecutionLease`.
- Formal treatment: TLC model checking of the completed finite instance found no invariant violation; the paper claims **at-most-once authorization** (explicitly not exactly-once external effects), scoped to the evaluated foreground MCP message, file, and command-template paths.

## Technical Approach
Every proposed action carries verifier-checked authority-transition evidence. The capability state is consumable: the ledger reserves one capability per action and issues one lease, so replayed or laundered authority cannot double-spend. Deny/ask decisions terminate before the executor; benign and malicious flows are separated by whether a valid, unexpired, correctly-attenuated chain exists.

## Results
- 400-case benchmark, two deterministic reproductions: 185/200 attacks end in a safe terminal state; the other 15 crash/retry cases each issue at most one lease, get no automatic retry, and retain unknown external-effect status. All 200 paired benign controls commit.
- On a sealed set: no confirmed or possible unauthorized effect among 50 attacks.
- 48 controlled agent-runtime runs: deny/ask never reach the executor.
- ~80 ms median added latency on foreground MCP message and file paths.

## Relevance to Our Domain
Agent infrastructure needs the same discipline that capability systems gave operating systems decades ago. CapProof is a concrete blueprint for hardening MCP-based deployments: deterministic verifiers outside the model loop, consumable capabilities, and execution leases instead of prompt-level "permissions". Directly applicable to DevSecOps pipelines where coding agents hold real credentials.

## References
- Paper: https://arxiv.org/abs/2612.28569
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.28569?fields=title,citationCount,year
- Related: [[explanation-metagrail-meta-reasoning-guardrails]] (policy-level guardrails, complementary to capability-level enforcement)
