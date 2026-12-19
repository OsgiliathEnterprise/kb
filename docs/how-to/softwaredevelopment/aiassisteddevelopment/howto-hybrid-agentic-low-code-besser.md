---
title: BESSER — A Hybrid Agentic Low-Code Workflow for Reliable AI Development
diataxis: How-to Guide
domain: software-development
topic: ai-assisted-development
source: 'arXiv: BESSER — A Hybrid Agentic Low-Code Workflow for Reliable AI Development
  (arXiv:2612.29338)'
source_url: https://arxiv.org/abs/2612.29338
date: 2026-12-19
keywords:
- knowledge-base
- ai-assisted-development
- software-development
- how-to
---
# The BESSER Method: A Low-Code Workflow for Reliable Agentic Development

## Overview
Alfonso, Cabot, Pawlak and Sulejmani (Dec 2026) describe a workflow that splits application generation between **deterministic low-code generators** and **LLM coding agents**, giving each the work it is good at. Low-code platforms produce reliable code but can't express every requirement; agents express anything from natural language but are unpredictable and token-hungry. BESSER generates deterministically everything the models can express and delegates only the remainder to an agent — with 68% of code (up to 94%) produced deterministically across ten real applications.

## Problem Statement
Pure agent development trades predictability, reviewability and cost for coverage; pure low-code trades coverage for reliability. The paper operationalizes the middle ground and defines the artifacts (models, generation requests, capability descriptions) that make the handoff auditable.

## How-to Procedure
1. **Requirements → models**: a coding agent translates natural-language requirements into reviewable application models plus a structured *generation request*. Human review happens here, on models — not on generated code.
2. **Gap analysis**: match the generation request against a library of generators using a shared **metamodel** describing requested components, capabilities and technology constraints in the same vocabulary as generator capabilities.
3. **Deterministic baseline**: run the generators to produce everything covered — the predictable, regenerable core of the application.
4. **Agent fills the gap**: the agent implements only functionality outside generator coverage.
5. **Handle change requests incrementally**: regeneration preserves agent-written code instead of clobbering it.
6. **Close the loop**: recurring agentic solutions are promoted into new generators, monotonically shrinking the non-deterministic fraction over time.
Implemented in the open-source BESSER low-code platform with requirement-to-code traceability.

## Results
Ten applications built with the workflow: **68%** of application code from deterministic generation; **up to 94%** when screens were also modeled. The remaining agent-authored fraction is small, reviewable, and traceable to specific gaps.

## Relevance to Our Domain
A concrete, reusable pattern for productionizing coding agents: constrain them with a capability-checked generation request rather than free-form prompts, keep a deterministic regeneration path, and institutionalize the agent's recurring output as first-class generators. Directly applicable to AI-assisted dev pipelines and agent-orchestration practice in this KB.

## References
- Paper: https://arxiv.org/abs/2612.29338
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.29338?fields=title,citationCount,year
- Related: how-to notes in `softwaredevelopment/ai-assisted-development` (coding-agent workflow series)
