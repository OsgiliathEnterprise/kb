---
title: 'Flowsh: An Information Flow-Controlled Shell for AI Agents'
diataxis: How-to Guide
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: Flowsh: An Information Flow-Controlled Shell for AI Agents (arXiv:2611.41839)'
source_url: https://arxiv.org/abs/2611.41839
date: 2026-12-01
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- how-to
---
# Flowsh: An Information Flow-Controlled Shell for AI Agents

## Overview
Flowsh is a design-and-implementation recipe for putting information-flow control (IFC) at the shell layer of an AI agent. A dynamic runtime monitor tracks taint-like flow metadata across command execution and persistent files, so that consequential actions influenced by untrusted data are blocked or escalated to approval — deterministically, without relying on the model to behave. Evaluated with an IFC-enabled agent on Terminal-Bench plus curated realistic scenarios, it reduces approval requests by 5–23× compared to a sandbox while preserving utility and requesting approval for every unsafe action.

## Problem Statement
The shell is what gives an AI agent its power — filesystem access, network access, code execution — and therefore its risk: prompt injection or goal pressure can turn that access into file corruption or data exfiltration. The two common mitigations both fail at the edges: human or AI approval of actions is error-prone at scale, and static sandboxing either limits what the agent can usefully do or does not provide strong security guarantees about *which* data influenced *which* action.

## Key Contribution
- **IFC extended to the shell**: a new dynamic runtime monitor that observes access to diverse resources, tracks IFC metadata across command execution and persistent files, and enforces policy on the effects of shell commands — not just on model outputs.
- **A concrete enforcement stack**: eBPF plus OverlayFS for filesystem monitoring, a man-in-the-middle proxy for network traffic monitoring, and per-context information-flow labels updated from observed inputs.
- **Two security properties with clean semantics**: (1) consequential actions are never influenced by untrusted data — preventing prompt-injection-driven harm; (2) data never flows to unauthorized readers — preventing exfiltration and oversharing. The system blocks or requests approval only when it cannot guarantee one of these properties.

## Technical Approach
To reproduce this workflow:

1. **Instrument the shell with a dynamic monitor.** Attach eBPF probes plus an OverlayFS layer to observe every filesystem access, and route network traffic through a man-in-the-middle proxy so both channels are visible to the monitor without modifying the agent's commands.
2. **Maintain flow labels per agent context.** Each command execution context carries information-flow labels; when the agent observes new inputs (web pages, tool outputs, files), update the context's labels with those of the observed data, marking untrusted sources as tainted.
3. **Track metadata across execution and persistence.** Labels must survive beyond a single command: IFC metadata is carried through command execution and written into persistent files, so later commands that read a tainted file inherit the taint.
4. **Enforce policy on command effects.** Before or during effect realization, check the two properties: would this consequential action be influenced by untrusted data? Would data flow to an unauthorized reader? If either cannot be ruled out, block the action or request human approval; otherwise let it run silently.

## Results
- With an IFC-enabled agent on Terminal-Bench and curated realistic scenarios: **5–23× fewer approval requests than a sandbox** while preserving task utility.
- The monitor requested approval for **every unsafe action** in the evaluation — no unsafe action passed unchallenged.
- The design separates "is this action safe?" from "who or what influenced it," which is why approval volume drops so sharply: only taint-influenced or unauthorized-reader actions escalate.

## Relevance to Our Domain
Our ai-agent-security coverage has accumulated many model-side defenses (prompt-injection detection, tool-description alignment, activation monitoring). Flowsh represents the complementary system-side end of that spectrum: a deterministic runtime monitor whose guarantees do not depend on the model's reliability — the same architectural direction as Microsoft Research's IFC-for-agents work and the broader eBPF-based agent-enforcement trend. For teams deploying terminal agents, it is a template for where to put enforcement (the shell, not the prompt) and what the enforcement primitives are (eBPF + OverlayFS + MITM proxy + label propagation).

## References
- Paper: https://arxiv.org/abs/2611.41839
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.41839
- Related work: Securing AI Agents with Information-Flow Control (Microsoft Research, arXiv 2607.08855); eBPF-based agent enforcement (eunomia-bpf.com/blog)
