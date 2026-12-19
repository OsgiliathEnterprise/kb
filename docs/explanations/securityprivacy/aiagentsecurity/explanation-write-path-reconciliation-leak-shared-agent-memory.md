---
title: A Write-Path Reconciliation Leak in Shared Agent Memory
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: A Write-Path Reconciliation Leak in Shared Agent Memory (arXiv:2612.12108)'
source_url: https://arxiv.org/abs/2612.12108
date: 2026-12-09
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# A Write-Path Reconciliation Leak in Shared Agent Memory

## Overview
Agent frameworks like Mem0 let the model maintain its own long-term memory: every write triggers an **extractor LLM** that reconciles the incoming message against previously retrieved memories. This paper shows the reconciliation step is an **access-control boundary that read-side isolation never covers**. A co-tenant who only ever reads and writes *its own* records can exfiltrate other users' private values through the write path itself — a class of leak invisible to defenses that gate memory reads.

## Problem Statement
Multi-tenant agent memory deployments apply per-user gating on reads. But writes also touch other users' data: to update a memory, the extractor retrieves and merges existing records. If that retrieval bypasses read-permission checks, the write path becomes a covert channel from victim records to attacker-owned records.

## Key Contribution
- **Attack**: configure Mem0 2.2.1 as one shared pool with per-user read gating (researchers' construction, omitting Mem0's native per-user id). An attacker makes a *wrong guess* about a victim's stored value; the wrong-guess write causes the extractor to retrieve the victim's record without a read-permission check and reflect its true value into a record the attacker owns.
- **Measured leak rate on the real library**: 252/270 wrong-guess writes succeeded across 30/30 targets, whenever the victim's stored memory named them.
- **Model-dependence, not vendor-dependence**: Claude Haiku and a current DeepSeek model each leak 252/270; gpt-4o-mini leaks 0/270. In the authors' re-implementation, 7/10 extractors leak at ≤0.06 — but an explicit "reconcile" cue embedded in the attacker's own message pushes 6/9 tested extractors to 0.87–1.00 leak rate.
- **Architectural, not prompt-level**: ablating Mem0's prompt rules isolates no single cause, and the attacker can supply the reconcile cue itself.
- **Fix by construction**: owner-scoping the extractor's retrieval context closes the value leak (the victim's record never enters the extractor) while preserving legitimate change-tracking.

## Technical Approach
Empirical black-box study on Mem0 2.2.1 plus a controlled re-implementation with 10 interchangeable extractors; leak rate measured per model, per prompt-cue condition, with prompt-rule ablations to test whether prompting can patch the flaw (it cannot).

## Results
Leak is near-deterministic (252/270) on the real library for two of three tested extractor models; cue injection makes most extractors leak at 87–100%. The proposed owner-scoped-retrieval mitigation eliminates the channel without breaking legitimate memory updates.

## Relevance to Our Domain
Directly applicable to our agent-memory and multi-tenant KB infrastructure: any shared vector/memory store whose *write* path runs an LLM reconciliation over retrieved context is an access-control boundary in its own right. Audit checklist derived: (1) does the write path retrieve beyond the writer's authorization scope? (2) can attacker-controlled text steer the extractor to echo retrieved values? (3) is the extractor's context owner-scoped? Published at AAAI-27 SPF-LLM workshop.

## References
- Paper: https://arxiv.org/abs/2612.12108 (published 2026-12-07; AAAI-27 Workshop on Security & Privacy Foundations for LLMs)
- Authors: Fei Wang, Nizar Kadri
- System under study: Mem0 2.2.1 (shared-namespace mode)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.12108
