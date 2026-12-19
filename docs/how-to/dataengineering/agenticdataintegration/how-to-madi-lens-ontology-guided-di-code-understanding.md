---
title: MaDI-Lens — Ontology-Guided LLM Agents for Data Integration Code Understanding
diataxis: How-to Guide
domain: data-engineering
topic: agentic-data-integration
source: 'arXiv: MaDI-Lens: Making Data Integration Code Comprehensible Through Ontology-Guided
  LLM Agents (arXiv:2612.28639)'
source_url: https://arxiv.org/abs/2612.28639
date: 2026-12-19
keywords:
- knowledge-base
- agentic-data-integration
- data-engineering
- how-to
---
# MaDI-Lens: Ontology-Guided LLM Agents for Data Integration Code Comprehension

## Overview
Schreiber & Margara (Dec 2026) tackle a persistent operational pain point: data integration (DI) code — ETL scripts, transformation pipelines — is functionally opaque because DI concepts (schemas, mappings, lineage) live implicitly in code structure and developer head-space, not in any queryable artifact. MaDI-Lens uses ontology-guided LLM agents to recover that semantic layer and answer DI comprehension questions over real-world DI codebases.

## Problem
DI code is a "cognitive artifact": its meaning is distributed across code structure and tribal knowledge. General-purpose code-understanding assistants fail because they lack a structured DI semantics — they can explain syntax but not what a mapping does to the data contract, lineage or semantics.

## How-to: make a DI codebase comprehensible with MaDI-Lens
1. **Define the DI ontology**: adopt a structured concept layer covering the DI lifecycle (sources, targets, mappings, transformations, execution semantics) — the backbone that grounds every agent answer.
2. **Extract structure**: run the tool's code-analysis stage to represent the repository's structural skeleton (call graphs, transformation units) beyond surface text.
3. **Bind concepts to code**: the ontology-guided agents link DI concepts from the ontology to concrete code regions, producing a semantic index over the codebase.
4. **Query through agent workflows**: ask comprehension questions from the paper's taxonomy of **11 DI understanding tasks** (e.g., tracing a field's transformation, explaining a join's semantics, locating mapping logic) instead of free-form prompts.
5. **Validate**: check answers against the semantic index; on a curated benchmark over **4 real-world systems (~350 lines of DI code each)**, the ontology-guided agent substantially outperforms general-purpose code assistants and prompt-based baselines.
6. **Operationalize**: the authors report production adoption — treat the semantic index as a maintained artifact alongside the code, refreshed as pipelines change.

## Results
Ontology guidance is the decisive factor: ablations show the same LLM drops to baseline performance without the DI concept layer. Gains are largest on lineage- and mapping-semantics questions where generic assistants hallucinate plausible but wrong data-flow explanations.

## Relevance to Our Domain
For our data-engineering notes (contracts, lineage, lakehouse operations), MaDI-Lens demonstrates that *domain ontology + code agents* is the pattern for taming ETL sprawl — a concrete countermeasure to the "nobody understands the pipeline" failure mode in DI governance, and a template for building domain-guided code agents in other verticals.

## References
- Paper: https://arxiv.org/abs/2612.28639 (14 pages, 5 figures, 4 tables)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.28639?fields=title,citationCount,year
- Related: [[explanation-datacontractscontractdrivenpipelines]] (data contracts framing)
