---
title: Coding Agents (Don't) Adhere to Process Requirements
diataxis: Explanation
domain: software-development
topic: ai-assisted-development
source: 'arXiv: Coding Agents (Don''t) Adhere to Process Requirements (arXiv:2612.12229)'
source_url: https://arxiv.org/abs/2612.12229
date: 2026-12-09
keywords:
- knowledge-base
- ai-assisted-development
- software-development
- explanations
---
# Coding Agents (Don't) Adhere to Process Requirements

## Overview
Software process rules — "reproduce the bug before editing", "re-verify after repair" — encode hard-won experience, and we now hand them to coding agents in prompts. This study asks whether agents actually *follow* those process requirements, and finds they largely don't: across four models run with mini-SWE-agent on 100 SWE-bench Pro tasks, agents comply with only **38.4%–52.5%** of the process requirements given to them, on average, even when the requirements are stated correctly.

## Problem Statement
Standard agent evaluation (patch vs. tests) verifies *outcomes*, never *process*. An agent can pass tests while skipping reproduce-before-fix, or claim verification it never performed. Without adherence measurement, process guidance in agent instructions is decorative.

## Key Contribution
- **Corpus**: 771 process requirements extracted from 51 real instruction sources (the conventions teams actually write for developers/agents).
- **Method — mutation testing of requirements**: each requirement set is run in original form and in *semantically mutated* forms (requirement removed, requirement reversed), so measured behavior can be compared against what the prompt actually asks for.
- **Finding 1 — low baseline adherence**: 38.4%–52.5% compliance under original requirements.
- **Finding 2 — instruction-following is partially decorative**: deleting a requirement from the prompt does lower adherence, but agents still perform it at 28.2%–42.4% — far above zero — meaning much "adherence" reflects prior habits, not instruction-following. Conversely, *reversing* a requirement lowers adherence to the revised version: agents under-respond to what the prompt actually says.
- **Implication**: process compliance must be built in — through training agents to follow process requirements and detecting/correcting violations **during agent runtime**, not by writing more prompt text.

## Technical Approach
Observational + experimental: extract requirements at scale from instruction corpora, mutate semantics to create counterfactual prompts, run four frontier models under a fixed scaffold (mini-SWE-agent) on SWE-bench Pro, and score per-requirement adherence rather than task resolution.

## Relevance to Our Domain
For our agent-governed development pipeline: AGENTS.md/process documents cannot be assumed effective — measured adherence hovers near a coin flip, and prompt edits move behavior less than expected. Enforce critical steps (reproduction, post-fix verification) mechanically: harness-level gates, required tool-call traces, and runtime monitors — the same conclusion our skills-safety work reached from the other direction. Complements the skill-effectiveness ablation (arXiv 2612.12725): skills that *locate* work; process mandates without enforcement don't.

## References
- Paper: https://arxiv.org/abs/2612.12229 (published 2026-12-08)
- Authors: Zipeng Ling, Dayi Lin, Prachi Patel, Summer Davies, Sarah Payne, Judge Hiciano, Gemma Garriga, Zhou Yang
- Artifacts: 771 requirements / 51 sources; mini-SWE-agent; SWE-bench Pro (100 tasks)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.12229
