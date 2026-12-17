---
title: 'Observability for Federated Systems of Systems: Lessons from a Space Domain
  Awareness Experiment'
diataxis: Explanation
domain: developer-tools-practices
topic: observability
source: 'arXiv: Observability for Federated Systems of Systems: Lessons from a Space
  Domain Awareness Experiment (arXiv:2612.25551)'
source_url: https://arxiv.org/abs/2612.25551
date: 2026-12-17
keywords:
- knowledge-base
- observability
- developer-tools-practices
- explanations
---
# Observability for Federated Systems of Systems — Lessons from the Arc Platform

## Overview
A software-architecture practitioner paper (ICSA 2026, short) addressing observability for **federated systems of systems**: many independently owned, separately developed systems that must deliver joint functionality (smart cities, air-traffic management, and — increasingly — multi-vendor AI/agent platforms). The authors apply their own prior framework for SoS observability to the **Arc** platform and extract lessons learned, with DevOps practice as the baseline they extend.

## Problem Statement
DevOps assumes one team owns the full feedback loop, so metrics/logs/traces can be defined end-to-end. In federated SoS, that assumption collapses: teams are autonomous, instrumentation lives in different organizations, telemetry formats and trust boundaries differ, and yet operators still need *system-level* situational awareness — nobody owns the whole pipeline, so classic observability simply never gets wired across boundaries.

## Key Contribution
- Application of the authors' framework for observability in federated SoS to a real platform (Arc), reporting **lessons learned** from that application.
- Validation of the framework's key aspects under the governance constraints of large-scale federation: joint responsibility for functionality, distributed control of telemetry, and centralization as a continuum rather than a binary choice.
- Argument that DevOps-era observability tooling must be augmented for federation: observability goals stay the same, but the *organizational* plumbing (who emits, who ingests, who may see) becomes a first-class architecture concern.

## Technical Approach
The paper's angle is architectural rather than tool-specific: it treats the federation's governance model (independent ownership, emergent behavior, managerial separation) as the design constraint for observability — instrumentation contracts must survive autonomy, and cross-system correlation has to work without central ownership of code. Lessons learned cover what broke when single-tenant observability assumptions were applied to federated deployment.

## Relevance to Our Domain
The best mental model in this batch for what "observability for multi-agent systems" actually requires: a fleet of LLM agents owned by different teams/vendors is a federated SoS in precisely this paper's sense — no one owns the end-to-end path, but someone must debug it. Read alongside our agent-trace diagnostics notes; it supplies the architectural vocabulary (federation, joint functionality, telemetry trust boundaries) that per-agent tracing literature lacks.

## References
- Paper: https://arxiv.org/abs/2612.25551
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.25551
- Related: explanation-trace-aligned-diagnostics-agentic-pipelines, explanation-cafes-ax-context-health-instrument
