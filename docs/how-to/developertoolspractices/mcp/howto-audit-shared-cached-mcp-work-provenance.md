---
title: Which Read Supplied That Reply? Auditing Shared and Cached MCP Work
diataxis: How-to Guide
domain: developer-tools-practices
topic: mcp
source: 'arXiv: Which Read Supplied That Reply? Auditing Shared and Cached MCP Work
  (arXiv:2612.04590)'
source_url: https://arxiv.org/abs/2612.04590
date: 2026-12-07
keywords:
- knowledge-base
- mcp
- developer-tools-practices
- how-to
---
# Which Read Supplied That Reply? Auditing Shared and Cached MCP Work

## Overview
An assistant asks a tool for a report. The reply is correct — but it does not say whether the tool actually read the file, *joined another request that was already reading it*, or reused an older cached result. Those are three different answers to an audit question, and shared work items / caches in MCP servers silently collapse them. This paper separates the three roles involved — the request that **started** the work, the call that **performed** it, and the requests that **received** the result — and measures what published MCP applications and tracing tools actually record about each.

## Problem Statement
Behavioral MCP evaluation (tool selection, task success, latency) cannot answer provenance questions. When servers deduplicate identical calls or serve from caches, the response decouples from the read that produced it, and auditors cannot reconstruct the evidence path after the fact.

## How-To: Audit Provenance of Shared/Cached MCP Work
1. **Model the three roles explicitly.** For every tool result, distinguish: initiating request, performing call, receiving requests. Provenance questions are answerable only if records keep the roles apart.
2. **Check what your tracing stack retains.** The paper validates records against independent ground truth — tool-call logs, file opens, cache writes, and delivery records. Key finding: *native tracing recovered delegation only when the required spans were retained* — so first verify span completeness before trusting delegation reports.
3. **Do not trust a cache flag as provenance.** A stock cache flag distinguished later cache hits, but *grouped a caller that shared pending work with the caller that started it* — request coalescing is invisible to hit/miss metadata.
4. **Preserve application-level producer references.** Across ten FastMCP runs, application-provided producer references survived the native cache path; complete write history also identified the tested cache fills. Prefer app-emitted producer references over infrastructure-only signals.
5. **Use existing provenance/workflow systems as positive controls.** They supplied additional corroborating records when reconciling what an MCP server claims versus what happened.
6. **Classify audit findings without over-indicting.** The framework identifies *which records can answer which audit questions* — missing information is recorded as unanswerable, deliberately **not** treated as a failed or unauthorized operation.

## Key Results
- Delegation is recoverable from native tracing, conditional on span retention.
- Cache-hit flags conflate request coalescing with cache reuse (grouping error demonstrated).
- FastMCP case study: producer references survive the native cache path; write history identifies fills.
- A role-separated audit model cleanly maps evidence sources to audit questions.

## Relevance to Our Domain
As MCP servers enter production agent stacks, this gives the realistic baseline for what today's tracing can and cannot answer about shared/cached tool work — and the concrete record types (spans, producer references, write history, delivery logs) to demand from an MCP gateway before relying on it for audits.

## References
- Paper: https://arxiv.org/abs/2612.04590
- Related in vault: `developer-tools-practices/mcp/explanation-fault-tolerant-mcp-servers-temporal-durable-execution.md`, `developer-tools-practices/mcp/explanation-mcp-context-tax-tool-schema-tokens.md`
