---
title: 'SoK: Shadow IT, Shadow AI, and the Shift from Artefact-Centred to Execution-Path
  Assurance'
diataxis: Explanation
domain: security-privacy
topic: security-principles
source: 'arXiv: SoK: Shadow IT, Shadow AI, and the Shift from Artefact-Centred to
  Execution-Path (arXiv:2612.16546)'
source_url: https://arxiv.org/abs/2612.16546
date: 2026-12-16
keywords:
- knowledge-base
- security-principles
- security-privacy
- explanations
---
# SoK: Shadow IT, Shadow AI, and the Shift from Artefact-Centred to Execution-Path Assurance

## Overview
Aamir, Chhetri, Grobler, Tariq & Thapa (arXiv:2612.16546, cs.CR/cs.AI/cs.CY, submitted 2026-12-10; arXiv DOI 10.48550/arXiv.2612.16546) systematise knowledge comparing **Shadow IT** and **Shadow AI** across organisational, security, and governance literature. The question: do Shadow IT assumptions and controls transfer to unauthorised generative/agentic AI use? Answer: partially — drivers and many controls carry over, but artefact-level visibility is structurally insufficient for AI.

## Key Findings
- **Continuity**: drivers of shadow use, plus security/governance concerns, are substantially shared. Classic Shadow IT controls remain largely applicable: service discovery, identity management, data protection, supplier review, sanctioned alternatives.
- **Discontinuity**: for some Shadow AI uses, service- or artefact-level visibility gives **only partial assurance**, because security/governance properties depend on what the use actually *realises*: capabilities, permissions, connections, context, outputs, and actions. Two employees using the same sanctioned chatbot under different contexts/permissions present different risk — invisible to artefact inventories.

## Conceptual Contribution
- **AI-use instance** — proposed as the primary unit of analysis, replacing the artefact/service: one instantiation of AI use with its concrete capability/permission/connection/context/output/action profile.
- **Execution-path assurance framework** — trace how an AI use acquires capability, accesses resources, exercises privilege, and influences downstream actions; tells security/risk/governance teams where established controls suffice and where execution-path visibility is additionally required.

## Method (Systematisation)
- **Corpus**: ~110 records in four groups — 55 Shadow IT / workplace-technology studies (historical baseline), 20 workplace-AI and emerging Shadow AI studies/reports, 6 technical AI-security studies (prompt injection, agent misuse), plus standards/industry sources (OWASP GenAI, NIST/NSA guidance, ISO/IEC). Searches in ACM DL + IEEE Xplore, broadened via Google Scholar with backward/forward snowballing; literature covered up to **31 July 2026**; no lower date bound (to keep foundational Shadow IT work); three authors screened/extracted, Kitchenham-style systematic review + scoping-review guidance for the emerging Shadow AI side. Interpretive synthesis (no inter-coder statistic — theory-building design).
- **Five research questions**: (1) how to conceptualise Shadow AI vs Shadow IT vs broader workplace AI; (2) drivers of emergence/adoption/persistence; (3) shared vs extended security/privacy/operational/accountability exposures; (4) where Shadow IT controls remain sufficient and where extra visibility is needed; (5) how to monitor/govern AI-use instances.
- Note: Shadow AI can also arise when an **approved** capability is used outside its authorised scope or governance conditions — approval of the service ≠ assurance of the use.

## Why Artefact Visibility Fails for AI (mechanisms)
Generative/agentic AI extends classic Shadow IT exposures (data egress, bypassed access controls, unsupported dependencies, unclear accountability) through new mechanisms: unreliable/hard-to-validate outputs; untrusted external content steering model behaviour (indirect prompt injection); and delegated tool authority propagating failures into organisational systems. Reconstruction of a consequential incident may therefore require evidence of **prompts, retrieved content, memory state, model outputs, tool invocations, delegated actions, and the permissions exercised across the execution path** — artefact and access logs alone identify the service without explaining the outcome.

## Execution-Path Assurance Framework (5 elements)
For a given AI-use instance the framework assesses:
1. **System and trust boundaries** — where the use sits relative to organisational boundaries.
2. **Capability and connectivity** — what the use can do and what it is connected to.
3. **Effective privilege** — permissions actually exercisable along the path (not just nominal role rights).
4. **Plausible threat and failure paths** — how capability + connectivity + privilege compose into incidents.
5. **Evidence sufficiency** — whether logs/provenance exist to reconstruct consequential activity (prompts, retrieved context, memory state, outputs, tool calls, approvals, exercised permissions).
Outcome: an assurance judgement — established controls **sufficient**, **require extension**, or **insufficient without execution-path visibility**.

## Open Problems Flagged
How to monitor, assure, and govern AI-use instances — in particular achieving sufficient execution-path visibility to assess consequential AI activity **without disproportionate monitoring or privacy intrusion**.

## Relevance to Our Domain
Frames our AI governance and agent-security notes: shadow-AI discovery (asset inventories, egress monitoring) is necessary but insufficient; the vault's runtime-protection and permission-flow notes (SnapClaw, gate failure semantics) are precisely execution-path assurance mechanisms. Useful conceptual vocabulary for policy documents: *AI-use instance*, *execution-path assurance*.

## References
- Paper: https://arxiv.org/abs/2612.16546 (author-accepted manuscript, 20 pages, 1 figure, 8 tables)
- DOI: https://doi.org/10.1145/3862624.3872463 — 22nd ACM Asia Conference on Computer and Communications Security (ASIA CCS '27), July 12–16 2027, Macau

*Source verification (2026-12-11): arXiv abs page verified — author list, ASIA CCS '27 acceptance, DOI, page/table counts confirmed. Semantic Scholar API was unreachable at enrichment time — bibliographic data taken from arXiv directly.*
