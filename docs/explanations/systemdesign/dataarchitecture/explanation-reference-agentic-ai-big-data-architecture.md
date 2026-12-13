---
title: Big Data Architecture for Large Organizations:Incorporating Generative AI and
  Agentic AI
diataxis: Explanation
domain: system-design
topic: Data-Architecture
source: 'arXiv: Big Data Architecture for Large Organizations:Incorporating Generative
  AI and (arXiv:2612.05877)'
source_url: https://arxiv.org/abs/2612.05877
date: 2026-12-06
keywords:
- knowledge-base
- Data-Architecture
- system-design
- explanations
---
# Big Data Architecture for Large Organizations:Incorporating Generative AI and Agentic AI

## Publication
- arXiv:2612.05877 \[cs.DC\], submitted 2026-12-03, CC BY 4.0. Authors: Fathima Nuzla Ismail, Shanika Amarasoma, Abira Sengupta. DOI: 10.48550/arXiv.2612.05877.

## Overview
A reference big-data framework for large organizations that extends the authors' **previous blueprint** into a fully updated framework for the generative-AI / agentic-AI / diverse-foundation-model era. Its two headline additions over prior literature: a dedicated **Agentic AI layer** and an expanded **AI infrastructure tier** that unifies MLOps and LLMOps. The framework is explicitly aligned to organisational objectives with flexibility, scalability and governance as first-class requirements. Cloud-based implementations on Google Cloud, AWS and Microsoft Azure are analysed against the abstraction.

## Layer Map (reference detail)
| Layer | Contents |
|---|---|
| **Agentic AI layer** (new) | Multi-agent orchestration; tool registries based on the Model Context Protocol (MCP); agent memory systems; Human-In-The-Loop (HITL) controls |
| **AI infrastructure tier** (expanded) | Unified MLOps + LLMOps; vector and knowledge stores; multi-provider AI gateway |
| **Data Ocean layer** | Ingestion/Storage with formal **Data Contracts** |
| **AI Trust, Governance & Security layer** (restructured) | Agent audit trails; responsible-AI dashboards; governance controls |
| **Analytics & BI tier** (consolidated) | Classical BI augmented with agentic analytics |

## Design Properties
- Architecture aligned to organisational objectives with flexibility, scalability and governance as first-class requirements.
- Agent behaviour is governed like data: audit trails and HITL checkpoints sit inside the governance layer rather than bolted onto agents.
- Tool access is standardized through MCP registries, decoupling agents from provider-specific integrations; the multi-provider gateway does the same for models.

## Relevance to Our Domain
A current, layered taxonomy that stitches together several vault threads — MLOps/LLMOps, agent infrastructure, data contracts, governance — into one target architecture. Useful as a checklist/reference when designing or reviewing an enterprise data platform that must host both classical analytics and agentic AI, and for deciding where MCP registries, agent memory and HITL controls belong.

## Deeper Detail (KB enrichment 2026-12-09, from paper full text)
- **Target profile:** organisations with many data domains, 10⁵–10⁶ LLM requests/day, regulated decisions (banking, healthcare, retail, telecom) where agent actions must be auditable.
- **Agentic AI layer has five components:** Agent Orchestrator (CrewAI, LangGraph, Microsoft Agent Framework), MCP Tool Registry (catalogues APIs, code execution, search, DB tools), Agent Memory Manager (episodic/semantic/working memory across sessions), HITL Interface (approval gates + override for consequential decisions), Agent Monitoring & Guardrails (runaway loops, cost overruns, policy violations).
- **Layer ordering is prescriptive:** models read data only through contract-checked data products; agents reach tools only via Tool Registry → AI Gateway → HITL gate.
- **Knowledge Store trinity:** Feature Store (classical ML) + Vector DB (RAG) + Knowledge Graph (structured agent reasoning).
- **Quantitative evaluation (analytical, from published cloud list prices):** model routing + prompt caching via the AI Gateway reduce modelled total cost by **48–59%**; storage tiering separately cuts the storage line by ~**70%**. Caveat: the routed-model task-quality floor is stated but **not measured**.
- **Methodology:** ATAM/CBAM-style scenario evaluation, but scenarios/utility weights were author-set, not elicited from a stakeholder workshop. End-to-end agent scenario: a finance agent's consequential write (partition backfill) is quarantined by a Data Contract schema-drift check, then executed only after HITL owner approval, fully audit-trailed — the paper's core claim is that contracts + HITL + audit are what make bounded *write* actions safe.
- **Artifacts:** companion repo with per-cloud diagrams and the reproducible cost model: https://github.com/GenomicAI/BigDataAI

## Industry Context (KB enrichment 2026-12-09, web)
The paper's Tool Registry + gateway design converges with vendor reference architectures: Microsoft's "enterprise agent mesh" (central hub = API Management model gateway + MCP inventory as system of record; Entra ID auth, no shared secrets, mandatory audit fields), AWS's open-source MCP Gateway & Registry (Apache 2.0; gateway-mediated tool calls with per-call audit logs, A2A agent discovery), and AWS Prescriptive Guidance's "tools gateway pattern" (centralized registry, versioning, approval workflows). Cross-vendor consensus: MCP servers must be registered in an inventory and consumed only through a governed gateway.

## References
- Paper: https://arxiv.org/abs/2612.05877
- Companion repo (diagrams + cost model): https://github.com/GenomicAI/BigDataAI
- Related in vault: [[how-to-recoon-cyber-range-pentesting-mcp]] (MCP tool surfaces), [[reference-machine-checkable-raci-agentic-ai-lifecycle]] (accountability layer for the AI Trust/Governance tier), Data-Architecture How-to collection
