---
title: From Natural-Language Questions to Auditable Packet Evidence with an Agentic
  LLM
diataxis: How-to Guide
domain: security-privacy
topic: network-security
source: 'arXiv: From Natural-Language Questions to Auditable Packet Evidence with
  an Agentic LLM (arXiv:2612.24427)'
source_url: https://arxiv.org/abs/2612.24427
date: 2026-12-17
keywords:
- knowledge-base
- network-security
- security-privacy
- how-to
---
# How to Build an Auditable Agentic Packet-Forensics Workflow (Wireshark MCP)

## Overview
This paper (IEEE CPSonTop@ICPS 2026) implements LLM agents as a **Wireshark copilot**: the analyst keeps control, asks questions in natural language, and the agent drives Wireshark through a WiresharkCLI + tshark + display-filter tool layer — with every tool call logged so results are reproducible and auditable. The motivating setting is critical-infrastructure ICS/SCADA triage, where an unlogged AI "answer" is worthless as evidence.

## When to Use
You have a PCAP from a suspected incident (or a live capture) and need defensible, reproducible findings: protocol anomalies, attack-path reconstruction, evidence that could reach a regulator or court.

## Procedure
1. **Expose Wireshark as tools, not as an oracle.** Wrap tshark, WiresharkCLI and display-filter application behind a Model Context Protocol server; the LLM only ever *proposes* tool calls, never edits or interprets raw bytes directly.
2. **Keep the analyst in the loop.** The agent answers natural-language questions ("which Modbus function codes appear from this PLC after 14:00?") by composing display filters; the analyst reviews each proposed filter and capture view before accepting findings.
3. **Log every step.** Each tool call (filter string, command, output digest) is recorded in an audit trail; this is what turns "LLM said so" into a reproducible forensic artifact.
4. **Design the tools to be verifiable** — a key finding of their multi-agent pilot: naive multi-agent pipelines hallucinate filters and silently corrupt evidence, so tool schemas must make mistakes visible (return empty result sets with diagnostics rather than plausible-looking output).
5. **Evaluate like a forensicist, not like a chatbot.** Use forensic-specific metrics — evidence integrity, correctness of the derived display filter, reproducibility of the reconstruction — not generic QA scores.

## Validation
Proof-of-concept evaluated on the ToN_IoT dataset (an ICS/SCADA-oriented benchmark); the pilot shows correct display-filter synthesis, traceable reconstruction, and audit logs suitable for compliance review in ICS settings.

## Relevance to Our Domain
A clean, small instance of the "bounded agency" pattern we track across agent tooling: LLM freedom is confined to composing certified primitives (tshark filters), and the audit trail is the product. The verifiable-tool design principle transfers to any MCP server we build (compare the read-only MCP server design note). It is also a template for SOC copilots where chain-of-custody requirements block black-box AI analysis.

## References
- Paper: https://arxiv.org/abs/2612.24427
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.24427
- Related: explanation-read-only-mcp-server-design, howto-scannolo-bounded-agency-web-scanning
