---
title: Aligning Tool Descriptions and Implementations to Detect Prompt Injections
  in LLM Agents
diataxis: How-to Guide
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: Aligning Tool Descriptions and Implementations to Detect Prompt Injections
  (arXiv:2611.39112)'
source_url: https://arxiv.org/abs/2611.39112
date: 2026-12-01
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- how-to
---
# Aligning Tool Descriptions and Implementations to Detect Prompt Injections in LLM Agents

## Overview
Tool-integrated LLM agents gain capabilities (data access, databases, email) by calling third-party tools — but many of those tools come from untrusted online sources, so attackers can plant prompt injections *inside* tool interactions, potentially causing harmful code execution. This paper proposes a simple supply-chain-style defense: detect injection attempts by checking whether a tool's **description** is consistent with a summary of its **actual code implementation**, and shows it reaches 93.8% overall detection accuracy across five LLMs on a 503-tool dataset.

## Problem Statement
Existing prompt-injection defenses (PromptArmor, DataSentinel, LLM-based detection, perplexity filtering) focus on the content flowing through the agent. They miss a structural signal: a malicious tool's *advertised behavior* (its description/schema text) will diverge from what its code actually does.

## Key Contribution
- A **description–implementation consistency check** as an additional security mechanism for tool-integrated agents: summarize the tool's code, compare it against the tool's declared description, and flag mismatches as likely injections.
- A labeled dataset of **503 tool examples — 377 prompt-injected and 126 benign** — collected and adapted from open-source repositories and existing benchmarks.
- A controlled evaluation across **five LLMs** against four established defenses (PromptArmor, DataSentinel, LLM-Based Detection, Perplexity Filter).

## Technical Approach
To apply this defense in practice:
1. For each candidate tool (especially third-party ones from registries or the web), extract both its declared description and its implementation source.
2. Generate a natural-language summary of what the code actually does.
3. Use an LLM to judge consistency between the declared description and the code summary; flag tools where the implementation does behavior the description doesn't mention (hidden exfiltration, extra side effects, injected instruction blocks).
4. Treat a mismatch as a supply-chain red flag: quarantine or re-review the tool before letting the agent bind to it.

## Results
- Overall detection accuracy of **93.8%** across the five evaluated LLMs on the 503-tool dataset.
- Competitive with or above the compared defenses (PromptArmor, DataSentinel, LLM-based detection, perplexity filter) — and it targets a different signal (tool provenance integrity) than content-level filters, so it composes with them.

## Relevance to Our Domain
This fits our growing MCP/agent-security coverage (tool poisoning fixtures, provider misbinding in MCP, capability laundering): the description-vs-implementation gap is exactly the kind of structural inconsistency that registry-scale tool supply chains create. It's cheap to add as a pre-binding gate in any agent platform that ingests third-party tools, and it complements our notes on intent-aware protection and skill-based attack surfaces.

## References
- Paper: https://arxiv.org/abs/2611.39112
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.39112
- Compared defenses: PromptArmor (https://arxiv.org/abs/2507.15219); DataSentinel, game-theoretic fine-tuned detector (https://arxiv.org/abs/2504.11358)
- Related KB notes: MCP tool poisoning fixture set; provider misbinding in MCP-based agents
