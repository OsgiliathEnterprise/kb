---
title: 'Tool Contract Upgrades: Preventing Old-Unit Carryover Errors in Agent Histories'
diataxis: How-to Guide
domain: ai-infrastructure
topic: agent-infrastructure
source: arXiv (2612.28359)
source_url: https://arxiv.org/abs/2612.28359
date: 2026-12-20
keywords:
- knowledge-base
- agent-infrastructure
- ai-infrastructure
- how-to
---
# Tool Contract Upgrades: Preventing Old-Unit Carryover Errors in Agent Histories

## Overview
When a tool's numeric argument silently changes unit (e.g., milliseconds → seconds) while the function name and schema fields stay identical, an LLM agent that keeps old verified calls in its conversation context will frequently re-emit the obsolete numeric encoding on its very first attempt. This paper quantifies the failure and — more usefully for practitioners — identifies which mitigations actually work. Turn it into a runbook for shipping breaking unit changes behind agent tool contracts.

## Problem
Agents learn "how to call this tool" partly from in-context successful examples. After an undocumented or poorly annotated unit change, those examples become poisoned demonstrations. The study (240 tasks, 8 unit-conversion directions, Qwen2.5-3B-Instruct and Llama-3.1-8B-Instruct) shows:
- Retaining **3 old-unit exchanges** → 72.3 % (Qwen) / 83.3 % (Llama) exact old-encoding first-attempt errors.
- Clearing history or swapping in length-matched unrelated exchanges → **0 % errors**.
- Appending "expired" annotations to obsolete receipts → unreliable (large residual carryover on Qwen, zero benefit on Llama).
- **Rewriting prior calls into schema-consistent new-unit views** → 0 % errors on Qwen, ~90 % reduction on Llama.
- Errors worsen with more retained exchanges and concentrate in **fine-to-coarse** unit upgrades.

## Procedure
1. **Treat any unit change to a numeric tool argument as a breaking contract change**, even if the name and parameter list are unchanged. Rename the parameter (e.g., `timeout_ms` → `timeout_s`) so old and new encodings are structurally distinguishable.
2. **Before serving traffic with the upgraded contract, rewrite the agent's retained history**: transform every prior tool call/receipt involving the changed argument into a new-unit, schema-consistent view (the paper's "normalized views" mitigation). Do not rely on deprecation annotations attached to old messages — they demonstrably fail.
3. **If history rewriting is infeasible, clear or quarantine** conversation history entries that contain old-unit calls. The paper shows removal eliminates carryover entirely.
4. **State the unit explicitly in every request**, alongside the upgrade notice — the benchmark's target requests always restated quantities in the upgraded unit; carryover still occurred, so this is necessary but not sufficient.
5. **Audit fine-to-coarse changes first** (e.g., ms→s, bytes→MB): these produced the worst error concentration.
6. **Regression-test with carryover probes**: replay N (≥3) old-unit verified exchanges before the target request and measure first-attempt exact-old-encoding rate; the acceptance criterion is 0 %.

## Verification
A correct rollout shows 0 % first-attempt old-encoding errors on carryover probes; any nonzero rate indicates un-rewritten history or an indistinguishable schema.

## Relevance to Our Domain
Every production agent platform version-manages its tool registry; this is the empirical evidence that *implicit* numeric semantics are part of the contract and that context windows act as a latent state that must be migrated like a database schema. Cross-links to our tool-contract and memory-management notes.

## References
- Paper: https://arxiv.org/abs/2612.28359 (Hangyi Zhao — sole author; 6 pages, 1 figure, submitted to ICAIBD 2027)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.28359
- Related: [[reference-alice-full-duplex-voice-runtime]], [[explanation-memdirector-policy-routed-longterm-memory]]
