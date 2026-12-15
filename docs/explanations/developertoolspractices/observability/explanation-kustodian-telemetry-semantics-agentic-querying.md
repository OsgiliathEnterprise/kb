---
title: Kustodian — Cloud Telemetry Semantics for Agentic Querying
diataxis: Explanation
domain: developer-tools-practices
topic: observability
source: arXiv
source_url: https://arxiv.org/abs/2612.20169
date: '2026-12-15'
keywords:
- knowledge-base
- observability
- developer-tools-practices
- explanations
---
# Kustodian — Cloud Telemetry Semantics for Agentic Querying

## Overview
LLM agents querying production telemetry hit a wall that has nothing to do with SQL skill: schemas tell you column *names and types* but not what the data *means*. Agents compensate by exploring at query time — sampling values, computing statistics, pattern-matching — and often lock onto the first plausible interpretation. The failure mode is silent: the query runs cleanly, returns numbers, and is wrong. Kustodian (Microsoft, with Jonathan Mace and Philip Bernstein among the authors) attacks this by moving semantic discovery **off the query path**: an agent-based pipeline builds reusable "semantic schemas" — descriptions of the service entity model, the physical telemetry, and the mapping between them — and stores them in a knowledge graph that querying agents consume directly.

## Problem Statement
The semantic gap between telemetry tables and the entities they observe makes agentic analytics unreliable. Query-time exploration is inefficient (heavy exploratory queries hammer the telemetry database) and fragile (premature convergence on wrong interpretations). Existing data catalogs capture lineage and types, not operational semantics.

## Key Contribution
- **Semantic schemas as a first-class artifact**: service entity model + physical telemetry + mapping, discovered a priori and reused across all agent queries.
- An **agent-based discovery pipeline** hardened against the failure modes of investigative agents: agents improvise bad investigation strategies and terminate early, so Kustodian supplies each agent with source code, query logs, documentation, and precomputed data analyses; guides it with playbooks for known classes of semantics; and tracks coverage to prevent premature termination.
- Production evaluation across three cloud services: agents answer telemetry questions with **82.8% accuracy with Kustodian vs 27.5% without**, while cutting total database CPU load **11.3×** (exploration queries eliminated).

## Technical Approach
Two planes: a *discovery plane* where instrumented agents mine code, docs, and historical queries to synthesize semantic schema entries recorded in a knowledge graph; and a *query plane* where analyst agents are grounded in those schemas instead of sampling raw data. The engineering interest is in the scaffolding — strategy playbooks per semantics class and progress tracking that forces full coverage before an agent may terminate.

## Results
- 82.8% vs 27.5% answer accuracy with/without semantic grounding, in production across three services.
- 11.3× reduction in telemetry database CPU from agents.

## Relevance to Our Domain
This is the grounding pattern for agentic observability: treat "what does this column mean" as a compiled, curated asset rather than a per-query inference. For our KB and any agent platform built on telemetry: precompute semantic schemas for the entity models agents must reason over, give discovery agents source/docs/logs and coverage tracking, and measure silent-failure rates (wrong-but-successful queries), not just execution success. Cross-link: MCP/agent-tooling notes, observability explanations, agentic-DB notes.

## References
- Paper: https://arxiv.org/abs/2612.20169 (arXiv:2612.20169, cs.DC/cs.DB, submitted 2026-12-12)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.20169
