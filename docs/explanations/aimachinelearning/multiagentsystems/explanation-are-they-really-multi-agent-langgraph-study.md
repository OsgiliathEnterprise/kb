---
title: Are They Really Multi-Agent? Architectures, Claims, and Containers in LangGraph
  Systems
diataxis: Explanation
domain: ai-machine-learning
topic: multi-agent-systems
source: 'arXiv: Are They Really Multi-Agent? Architectures, Claims, and Containers
  in LangGraph (arXiv:2612.05071)'
source_url: https://arxiv.org/abs/2612.05071
date: 2026-12-03
keywords:
- knowledge-base
- multi-agent-systems
- ai-machine-learning
- explanations
---
# Are They Really Multi-Agent? Architectures, Claims, and Containers in LangGraph Systems

## Overview
Mastouri, Ksontini & Barrak (arXiv:2612.05071, submitted 2026-12-03; accepted at the AAAI 2027 Workshop on Agentic Software Engineering) run a source-level audit of **443 open-source LangGraph systems that ship deployment artifacts**. They compare what the code actually implements against what the repositories claim, and trace how logical agents map to container deployments. The headline finding: most "multi-agent" systems are fixed workflows or single-agent apps, and a large share of architectural claims overstate agent multiplicity.

## Problem Statement
LLM agents increasingly shape frameworks, benchmarks, and deployment platforms, yet the distinction between a *workflow* and an *agent* is applied inconsistently across the ecosystem. Little was known about how multi-agent systems are actually implemented, described, and deployed — so benchmarks, datasets, and platform tooling risk being built on advertised architectures rather than real ones.

## Key Contribution
- Source-level architecture inventory of 443 LangGraph repositories with deployment artifacts.
- Direct comparison of implemented architectures versus repository claims (README/docs).
- Mapping of logical agents to container deployments — a dimension no prior study covered at this scale.
- Full replication package published (Zenodo DOI: 10.5281/zenodo.24770819).

## Findings
- **67.3%** of the studied systems are fixed workflows or single-agent applications — not multi-agent in any meaningful sense.
- **40.7%** of systems that make architectural claims overstate their agent multiplicity.
- Two-thirds of fixed-roster multi-agent systems hide agents beyond the outer graph, so a surface-level read of the topology undercounts (or misrepresents) the design.
- Only **three** systems assign an agent role its own container — deployment topology rarely mirrors the logical agent decomposition.
- Multi-agent systems are substantially more likely to execute model-generated code, often **without isolation** — a concrete security differentiator between "multi-agent" and "single-agent/workflow" deployments.

## Technical Approach
Three-part empirical method: (1) parse each repository's source to reconstruct the actual agent/graph architecture; (2) extract the architectural claims from documentation and compare claim vs implementation; (3) inspect deployment artifacts (Dockerfiles, compose specs, platform configs) to map logical agents onto containers. The combination of source analysis and deployment inspection is what lets the study separate "advertised multi-agent" from "deployed multi-agent."

## Relevance to Our Domain
A reality check for anyone designing or evaluating agent systems: before trusting a "multi-agent" label — in a paper, a product, or a benchmark dataset — verify it against source and deployment topology. The isolation finding matters beyond architecture review: executing model-generated code without sandboxing is a direct attack surface that scales with the (claimed) number of agents. For benchmark designers, the study argues for datasets representative of what agentic systems actually are, not what they claim to be.

## References
- Paper: https://arxiv.org/abs/2612.05071
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.05071
- Replication package: https://doi.org/10.5281/zenodo.24770819
