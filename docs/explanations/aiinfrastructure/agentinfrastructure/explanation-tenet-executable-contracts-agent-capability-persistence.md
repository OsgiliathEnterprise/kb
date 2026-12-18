---
title: TENET — Executable Contracts and Version Selection Govern Capability Retention
  in AI Agents
diataxis: Explanation
domain: ai-infrastructure
topic: agent-infrastructure
source: 'arXiv: Executable contracts and version selection govern capability retention
  in artificial intelligence agents (arXiv:2612.29296)'
source_url: https://arxiv.org/abs/2612.29296
date: 2026-12-18
keywords:
- knowledge-base
- agent-infrastructure
- ai-infrastructure
- explanations
---
# TENET — Contracts as the Missing Persistence Layer for Agent Capabilities

## Overview
TENET (Yu & Wang, arXiv:2612.29296, 17 Dec 2026) attacks the **capability-retention problem**: agents (studied here as scientific control software handed over across isolated sessions) can archive every revision of a program and still *lose verified physical capability* — the archive records code, not the qualified ability to actually operate hardware. Built atop the **OmniForge** framework, TENET is an executable-contract discipline that binds each transferable program to a typed record with governance semantics, so capability survives handovers instead of silently degrading.

> Zookeeper note (2026-12-19): this note was corrected against the verified arXiv abstract; an earlier ingest described generic declare/admit/match/commit primitives that do not appear in the paper.

## Problem Statement
Version archives preserve *artifacts*, not *qualified capability*. Across generational handovers, a lineage of programs can pass endpoint tests yet lose continuity: catalogue filtering alone left **only 1 of 1,824 targets uninterrupted across five generations**, despite 246 passing at both endpoints. Something beyond archiving is needed to govern which program version an agent may deploy.

## Key Contribution
- Formalization of capability retention for AI agents as a governance problem distinct from code preservation.
- **Executable contracts**: each transferable program is bound to a **typed six-tuple record**.
- **Orthogonal cryptographic hashes** decouple *computational identity* (what the program is) from *qualification authority* (who certified it), so re-qualification and re-compilation don't collide.
- Enforcement of **deployment selection and rollback gating** — contracts decide what may run and when a rollback is admissible.

## Technical Approach & Scale
Evaluated on **1,753 frozen programs** and **1,358,528 simulated robot-arm replays**, plus three additional engineering workloads verifying provenance invalidation and applicability refusal. Two mechanisms mattered most (see Results); the study also demarcates *formal governance* from *physical modelling competence*, and found that orthogonalizing operating cues **reversed** dispatch gains.

## Results
- **Validation selection**: uniform eight-target validation selection on frozen archives narrowed TENET's extended-model lead over a tool-graph baseline from **33.07 to 4.69 percentage points** — much of the apparent advantage was selection, not contracts.
- **Continuity gating**: per-handover continuity gating cut mid-lineage losses from **419 to 7** across 3,770 endpoint-passing tasks — the strongest effect in the paper.
- Companion workloads verify provenance invalidation and applicability refusal behave as specified.

## Relevance to Our Domain
Speaks directly to the KB's agent-infrastructure agenda (skill stores, memory layers, agent platforms): contracts are a stronger persistence unit than prompts or skills because they bundle verification, identity and policy. The honest lesson for capability-registry design is the ablation: *gating at handover beats richer records* — invest in continuity checks, not schema decoration.

## References
- Paper: https://arxiv.org/abs/2612.29296 (Tianyi Yu, Lilin Wang; 24 pp + 38-pp supplementary; cs.AI/cs.RO/cs.SE)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.29296
- Related: explanation-ai-agent-identity-patterns-production.md, explanation-lyco-memory-layer-pgvector-agent-memory.md
