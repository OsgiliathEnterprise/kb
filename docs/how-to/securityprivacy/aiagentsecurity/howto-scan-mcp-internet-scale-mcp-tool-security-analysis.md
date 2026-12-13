---
title: 'Agent Smith in Action: Internet-scale, Automated Security Analysis of MCP
  Tools'
diataxis: How-to Guide
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: Agent Smith in Action: Internet-scale, Automated Security Analysis
  of MCP (arXiv:2611.36552)'
source_url: https://arxiv.org/abs/2611.36552
date: 2026-11-30
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- how-to
---
# Agent Smith in Action: Internet-scale, Automated Security Analysis of MCP Tools

## Overview

SCAN-MCP is a tool-chain-aware framework for detecting security flaws in MCP (Model Context Protocol) servers at internet scale. Its core claim: independently developed tools are composed *at runtime* by an LLM or user through files, shared state, parameters, and conversational context — so exploitable chains arise even when every individual tool looks benign. Accepted at ICSE 2027 (12 pages; arXiv:2611.36552, cs.CR/cs.AI/cs.SE, 26 Nov 2026).

## Problem Statement

Conventional source-level call graphs do not contain the implicit cross-tool dependencies that MCP composition creates — a file written by tool A read by tool B, shared state, parameters threaded through conversation. Rule-based and interprocedural analyzers therefore miss ecosystem-scale risks: auditing each server in isolation cannot see the chain. This matters now that MCP is the de facto interface for agent-to-tool connectivity (the NSA published "MCP Security Design Considerations" in May 2026; earlier work like MCP-Scanner at ICSE 2026 focused on single-server vulnerabilities).

## How To Audit an MCP Ecosystem with SCAN-MCP

The pipeline combines LLM proposals with deterministic screening:

1. **LLM-assisted tool-handler mapping** — the LLM proposes which handlers correspond to which tools/behaviors.
2. **Tree-sitter-based static slicing** — extract relevant code slices per handler.
3. **Semantic source-and-sink inference** — the LLM proposes data flows and proof-of-concept sketches for potential exploits.
4. **Inter-tool dependency graph construction** — build the cross-tool dependency structure (files, shared state, parameters, context) that call graphs lack.
5. **Deterministic structural and type checks** — screen every LLM proposal; only proposals surviving static checks proceed.
6. **Manual validation in an isolated sandbox** — analysts confirm reports from a sampled subset of servers in isolation (the human-in-the-loop gate).

## Results

- Corpus: **10,121 MCP servers** with **90,200 discovered tools** → 27,123 reported findings, including **8,422 tool-chain reports (31.05%)**.
- On a language- and marketplace-stratified subset of 100 servers: **105/130 single-tool** and **19/20 tool-chain** reports confirmed → **124/150 = 82.67% overall precision**, the highest observed among the evaluated analyzers on that subset.
- Control experiment: a sink-only configuration (no cross-tool analysis) reproduced the asserted effect in **0 of 19** confirmed tool-chain cases — i.e., the tool-chain dimension is not optional, it is where the findings live.

## Relevance to Our Domain

- Extends our MCP security notes (filesystem capability laundering at scale, provider misbinding in tool names) from *measuring* risks to *detecting* them: SCAN-MCP is the first framework whose audit unit is the composed tool chain rather than the single server.
- The LLM-proposes / static-checks-screen / human-validates pattern mirrors our other agent-audit notes (Self-Evolving Static Analysis, PatchBench) and gives a reusable recipe for ecosystem-scale analysis with bounded trust in the LLM.
- Practical rule of thumb for MCP adopters: a clean per-server scan is not a clean ecosystem — 31% of findings here only exist at the chain level.

## Related measurement work

SCAN-MCP detects flaws in *live* servers; a complementary line of work tracks what has actually been *disclosed*. He, Patel & Wang (arXiv:2611.11104, Data4SoftSec / IEEE SPW 2026) curated MCP-related CVE disclosures — 119 records retrieved through Feb 2026 filtered to a validated snapshot of **24 MCP vulnerabilities**, with 96.7% inter-rater agreement on the exclusion audit (their filtering explicitly handles acronym ambiguity, since "MCP" collides with other expansions in CVE text). In that snapshot, **87.5% of validated vulnerabilities are Critical or High severity**, and **injection + path traversal account for 66.7%** of cases — consistent with SCAN-MCP's finding that the ecosystem's real risk lives in data-flow composition (untrusted input reaching sinks across tool boundaries) rather than single-server bugs. The dataset, reproducibility tooling, and a maintenance workflow are released on Hugging Face and kept updated beyond the 24-record snapshot.

## References

- Paper: https://arxiv.org/abs/2611.36552
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.36552
- Related: Tracing MCP Security Vulnerabilities — CVE-derived dataset (He, Patel, Wang; Data4SoftSec / IEEE SPW 2026): https://arxiv.org/abs/2611.11104 · maintained dataset: https://huggingface.co/datasets/XuViewer/mcp-vulnerability-dataset
- Related KB notes: [Filesystem Capability Laundering in MCP Servers](../../../explanations/securityprivacy/aiagentsecurity/explanation-mcp-filesystem-capability-laundering-mcp-fsd.md), [Provider Misbinding in MCP-Based AI Agents](../../../explanations/securityprivacy/aiagentsecurity/explanation-mcp-provider-misbinding-tool-names.md)
