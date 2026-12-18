---
title: History-Aware and Scope-Constrained Skill Evolution for Coding Agents
diataxis: How-to Guide
domain: developer-tools-practices
topic: ai-coding-agents
source: 'arXiv: History-Aware and Scope-Constrained Skill Evolution for Coding Agents
  (arXiv:2612.28888)'
source_url: https://arxiv.org/abs/2612.28888
date: 2026-12-18
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- how-to
---
# EvoGraph — History-Aware, Scope-Constrained Skill Evolution for Coding Agents

## Overview
Coding agents that distill reusable "skills" from completed task trajectories hit two failure modes as the repository keeps changing: **knowledge degeneration** (repeated updates make skills progressively redundant or over-fitted to whatever task triggered the last update) and **cross-repository contamination** (experience from repo A silently edits knowledge that should only apply to repo B). EvoGraph addresses both by treating the skill library as a versioned graph instead of a mutable list, and it delivers 6.9–14% relative resolution-rate gains on SWE-bench Verified/Pro across four models.

## When to Use This
You run a coding agent that accumulates persistent skills/notes across tasks (see [[how-to-wikiskill-compiling-agent-experience-into-persistent-knowledge]], [[how-to-synapse-agent-skill-program-repair]]) and you observe skills that grow stale, bloat, or misfire when the agent works in a different repository.

## Procedure
1. **Represent reusable knowledge as discrete skills**, not as one monolithic memory file. Each skill must be independently retrievable and independently versionable.
2. **Maintain an Evolution History Graph (EHG).** Every skill version is a node; record the *relations* between versions — revision, derivation, and consolidation. Never overwrite history in place.
3. **Evaluate every proposed update against history.** Before accepting an update to skill S, compare the proposal against S's earlier versions and against evolution-related skills in the graph. This is what prevents the ratchet effect where each update nudges the skill toward the latest task's specifics.
4. **Record a repository scope for each skill** in the EHG.
5. **Constrain retrieval by scope.** At task time, only retrieve skills whose recorded scope includes the current repository (plus genuinely repository-generic skills).
6. **Constrain updates by scope.** A trajectory from repo A may modify only skills whose scope admits repo A — blocking cross-repository contamination at write time, not read time.
7. **Benchmark the loop.** The authors evaluate on SWE-bench Verified and SWE-bench Pro with Qwen3.6-27B, GPT-5 mini, DeepSeek-V4-Flash, and GPT-6-Luna.

## Results
Average **relative improvements of 6.90%–14.04% in resolution rate** over all baselines across the four models. The gain comes from the two constraints (history-aware update evaluation + scope gating), not from a stronger base model.

## Relevance to Our Domain
This directly informs how we curate agent skill libraries (the Hermes skills model and [[howto-vise-verifier-independent-skill-evolution]]): version graphs + scope tags are cheap, model-agnostic hygiene that any skill framework can adopt. It also connects to the anti-persistence findings ([[explanation-anti-persistence-agent-memory]]) — persistent knowledge helps only when its update and retrieval paths are disciplined.

## References
- Paper: https://arxiv.org/abs/2612.28888
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.28888
