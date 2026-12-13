---
title: 'Living-off-the-Agent: Enforcing MCP-to-Kernel Capability Boundaries'
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: Living-off-the-Agent: Enforcing MCP-to-Kernel Capability Boundaries
  (arXiv:2612.03557)'
source_url: https://arxiv.org/abs/2612.03557
date: 2026-12-03
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# Living-off-the-Agent: Enforcing MCP-to-Kernel Capability Boundaries

## Overview
The paper formalizes a new threat class — **Living-off-the-Agent (LotA)** compromises — that arises when autonomous coding agents connect to endpoints via the Model Context Protocol (MCP). Such agents routinely spawn shells, run test suites, edit configuration files, and open network sockets: *normal software engineering looks like post-exploitation activity* to Endpoint Detection and Response (EDR) tooling. The paper establishes a precise boundary between two attack classes and presents **LotAGuard**, a sub-millisecond cross-layer runtime monitor (Linux eBPF + Windows Sysmon/ETW) that enforces MCP-to-kernel capability boundaries. Targeted at USENIX Security 2027; code and artifacts are open-sourced.

## Problem Statement
EDR tools cannot distinguish an agent doing legitimate SWE from a compromised agent exfiltrating, because both produce the same OS-level events (child processes, file writes, sockets). A usable defense needs: (1) a threat model that separates *cross-boundary* attacks (observable at OS/protocol layers) from *in-envelope semantic* attacks (not observable there), and (2) a monitor that attributes OS activity back to the MCP tool call that caused it — even across PID recycling, deferred server tasks, and multi-week uptimes.

## Key Contribution
- **Formalized LotA threat model with a two-class boundary**:
  - **Class-I cross-boundary attacks** — ungrounded secret reads, persistence writes, asynchronous child or IPC escapes, dormant rule triggers; observable at OS and protocol layers.
  - **Class-II in-envelope semantic attacks** — logic bugs introduced into authorized files, data piggybacking over approved endpoints; *not* detectable from the OS envelope by design (they require code-diff review / cross-session flow gates).
- **LotAGuard**, built on three mechanisms:
  1. **Incarnation-safe, memory-bounded causal attribution** linking MCP tool calls to OS process trees across post-response escapes, rapid PID recycling, deferred server tasks, and multi-week uptime — paired with rarity-weighted contracts and three-tier dispositions (allow / step-up prompt / block).
  2. **Hunk-blame differential lineage tracking** for persistent rule files (CLAUDE.md, .cursorrules) without taint explosion.
  3. **Task-level evaluation** that avoids paired-OS pseudo-replication in benchmarks.

## Technical Approach
LotAGuard sits as a runtime monitor on the kernel/endpoint layer (eBPF on Linux, Sysmon/ETW on Windows). When an MCP tool call executes, the monitor records its process-tree "incarnation" and follows causality forward — safely handling PID reuse and deferred work — so that any later OS event can be attributed to the originating tool call or flagged as ungrounded. Rarity-weighted contracts encode what is *unusual* for a given task class; three-tier dispositions keep the operator in the loop (step-up prompt) rather than only binary block/allow.

## Results
- Across verbatim AgentDojo and InjecAgent benchmarks: **detects all Class-I attacks (16/16) with zero false positives**, while leaving Class-II semantic edits (0/4) outside its OS envelope by design.
- Across 100 SWE-bench Verified engineering tasks: **zero blocking false positives, 1% step-up prompts**, resident state **under 15 KB** over a 14-day soak.
- Substantially outperforms signature EDR, whole-graph provenance, and argument-only guards on real open-source repositories; the paper also delineates where adaptive semantic evasions still require cross-session flow gates and code-diff review.

## Relevance to Our Domain
A foundational reference for the KB's **AI agent security** coverage: it names the problem (agent activity ≈ post-exploitation signature), draws the detectability boundary (Class-I vs Class-II) that should frame any MCP deployment's monitoring strategy, and provides a measured monitor with near-zero operational overhead. Pairs naturally with the intent-bound authorization note (SemFW) — one defends at the protocol boundary, this one at the kernel boundary.

## References
- Paper: https://arxiv.org/abs/2612.03557
- Code and artifacts: https://github.com/jeremy1392/LotAGuard
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.03557
