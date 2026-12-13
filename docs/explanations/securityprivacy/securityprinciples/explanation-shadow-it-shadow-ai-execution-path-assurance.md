---
title: 'SoK: Shadow IT, Shadow AI, and the Shift from Artefact-Centred to Execution-Path
  Assurance'
diataxis: Explanation
domain: security-privacy
topic: security-principles
source: 'arXiv: SoK: Shadow IT, Shadow AI, and the Shift from Artefact-Centred to
  Execution-Path (arXiv:2612.16546)'
source_url: https://arxiv.org/abs/2612.16546
date: 2026-12-11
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

## Open Problems Flagged
How to monitor, assure, and govern AI-use instances — in particular achieving sufficient execution-path visibility to assess consequential AI activity **without disproportionate monitoring or privacy intrusion**.

## Relevance to Our Domain
Frames our AI governance and agent-security notes: shadow-AI discovery (asset inventories, egress monitoring) is necessary but insufficient; the vault's runtime-protection and permission-flow notes (SnapClaw, gate failure semantics) are precisely execution-path assurance mechanisms. Useful conceptual vocabulary for policy documents: *AI-use instance*, *execution-path assurance*.

## References
- Paper: https://arxiv.org/abs/2612.16546 (author-accepted manuscript, 20 pages, 1 figure, 8 tables)
- DOI: https://doi.org/10.1145/3862624.3872463 — 22nd ACM Asia Conference on Computer and Communications Security (ASIA CCS '27), July 12–16 2027, Macau

*Source verification (2026-12-11): arXiv abs page verified — author list, ASIA CCS '27 acceptance, DOI, page/table counts confirmed. Semantic Scholar API was unreachable at enrichment time — bibliographic data taken from arXiv directly.*
