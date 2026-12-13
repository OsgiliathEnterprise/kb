---
title: 'Repairing Model Context Protocol Software: Fix Patterns, Benchmark, and Agent
  Evaluation'
diataxis: How-to Guide
domain: developer-tools-practices
topic: mcp
source: 'arXiv: Repairing Model Context Protocol Software: Fix Patterns, Benchmark,
  and Agent (arXiv:2611.39113)'
source_url: https://arxiv.org/abs/2611.39113
date: 2026-12-01
keywords:
- knowledge-base
- mcp
- developer-tools-practices
- how-to
---
# Repairing Model Context Protocol Software: Fix Patterns, Benchmark, and Agent Evaluation

## Overview
MCP servers connect language models to external tools and services. Prior work characterized *where* MCP servers fail; this paper studies *how developers actually repair them* and how well automated agents can perform those repairs. It contributes a taxonomy of real fixes (10 repair groups, 60 action patterns), a reproducible benchmark (MCP-RepairBench, 60 tasks from 25 repositories), and an evaluation showing an MCP-aware repair agent with evaluator feedback nearly doubles first-attempt resolution over a baseline using the same model.

## Problem Statement
Two open questions: (1) what do real MCP repairs look like — which files change, how large are patches, and can they be organized into reusable patterns? (2) can automated systems actually perform these repairs, and does MCP-specific awareness help?

## Key Contribution
- **Empirical repair taxonomy**: 221 issues with verified fixes analyzed; 197 repairs classified into **10 repair groups** and **60 action patterns** using independent open coding and affinity diagramming. Fixes change a **median of two files and 59 lines**. Patch structure differs across repair groups, but there are no significant differences in repair timing.
- **MCP-RepairBench**: 60 real repair tasks from 25 repositories with pinned buggy and fixed revisions, behavioral evaluators, and reproducible offline environments — built from a separate bug-report corpus to avoid contamination.
- **Agent evaluation**: an MCP-aware repair agent with evaluator feedback resolves **34 tasks on the first attempt** and **41 within three attempts**, versus **18 and 26** for a baseline using the same model and per-attempt limits.

## Technical Approach
To reproduce this workflow:
1. **Mine real fixes**: collect MCP server issues with verified fixes; classify each repair via open coding into groups, then affinity diagramming into action patterns (this yields the checklist of what repairs typically touch).
2. **Build a reproducible task set**: pin both buggy and fixed revisions per task, attach behavioral evaluators (not just diff matching), and provide offline environments so runs are deterministic.
3. **Run an MCP-aware repair agent with evaluator feedback in a loop**: give the agent the bug report plus evaluator output after each attempt, and allow up to three attempts. The awareness (MCP protocol context) plus feedback is what separates it from the same-model baseline.

## Results
- MCP-aware agent: 34/60 first-attempt, 41/60 within three attempts; baseline (same model, same limits): 18/60 and 26/60.
- Remaining failures cluster around: **configuration, packaging, exact response requirements, and changes that must be coordinated across files** — the hard tail of MCP repairs.

## Relevance to Our Domain
Directly actionable for anyone maintaining MCP servers (a fast-growing part of our agent-infrastructure stack): the 10-group/60-pattern taxonomy is a ready-made checklist for triaging MCP bugs, and the median patch size (2 files / 59 lines) calibrates expectations for automated repair. The benchmark design — pinned revisions + behavioral evaluators + offline environments — is the right template for any protocol-software repair testbed, and it complements our existing notes on real faults in MCP software and runtime fault taxonomies.

## References
- Paper: https://arxiv.org/abs/2611.39113
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.39113
- Related work: Real Faults in Model Context Protocol (MCP) Software (arXiv 2603.05637); A Taxonomy of Runtime Faults in MCP Servers (arXiv 2606.05339)
