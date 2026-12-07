---
title: Big Data Architecture for Large Organizations:Incorporating Generative AI and
  Agentic AI
diataxis: Explanation
domain: system-design
topic: Data-Architecture
source: arXiv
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

## References
- Paper: https://arxiv.org/abs/2612.05877
- Related in vault: [[how-to-recoon-cyber-range-pentesting-mcp]] (MCP tool surfaces), [[reference-machine-checkable-raci-agentic-ai-lifecycle]] (accountability layer for the AI Trust/Governance tier), Data-Architecture How-to collection
