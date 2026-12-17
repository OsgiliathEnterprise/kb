---
title: When Skill Libraries Help Coding Agents — The Routing/Adherence/Scope Diagnostic
diataxis: How-to Guide
domain: developer-tools-practices
topic: ai-coding-agents
source: 'arXiv: When Skill Libraries Help Coding Agents: Lessons for Practice (arXiv:2612.26833)'
source_url: https://arxiv.org/abs/2612.26833
date: 2026-12-17
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- how-to
---
# Diagnosing Why a Skill Library Does (Not) Improve Your Coding Agent

## Overview
Thangarajah, Chen and Hassan (a team with a strong empirical-SE pedigree) tackle a practical pain point: teams adopt skill libraries for debugging/testing/verification because published benchmarks look good, then see no benefit — or cannot tell whether the library is bad, the routing is bad, or the harness is bad. They propose a **three-condition diagnostic** — routing, adherence, scope — implement it as a lightweight Python tool, and validate it across 54 settings (3 libraries × 3 models × 2 harnesses × 3 benchmarks). The punchline: significant task-resolution gains occur *only when all three conditions are sufficiently supported*, and only broadening verification scope (not fixing routing or adherence alone) produced a significant improvement (+11.3% on a bug-fixing benchmark).

## Problem Statement
Popularity and leaderboard scores don't predict whether a skill library will help *your* agents on *your* tasks, and comprehensive per-library evaluation is too expensive to run ad hoc. Teams need a cheap triage procedure that localizes the failure before committing to adoption or a full study.

## Procedure: The Three-Condition Diagnostic
1. **Routing check** — *do relevant skills reach the agent?* Instrument the harness to log which skills were surfaced/injected for each task. If the right skill never enters context, nothing downstream matters.
2. **Adherence check** — *does the agent follow the prescribed workflow?* Given that the skill reached context, verify the agent actually executes the workflow steps (not a paraphrase). Compare trajectories against the skill's declared procedure.
3. **Scope check** — *does verification cover the task requirements?* Even a faithfully executed skill fails if its verification step doesn't assert what the task actually requires (classic "passes the visible tests, misses the requirement" gap).
4. **Interpret jointly.** Run across a sample of your real tasks. Per the study's evidence, expect significant improvements only where routing AND adherence AND scope all pass; treat partial passes as diagnostic signals, not adoption criteria.
5. **Prioritize fixes by expected yield.** The study found strengthening routing or adherence alone changed behaviour without significant resolution gains, while **broadening verification scope** delivered the only significant lift (+11.3%). Bias remediation effort toward verification coverage first.

## Key Findings
- Libraries substantially change agent behaviour in most settings, yet **only 9 of 54 settings** showed statistically significant task-resolution improvements.
- Gains concentrate where all three conditions hold.
- Verification-scope fixes out-performed routing/adherence fixes for resolution rate.

## Relevance to Our Domain
This is the practice companion to our skill-effectiveness literature ([[howto-agent-skill-effectiveness-ablation]], [[how-to-wikiskill-compiling-agent-experience-into-persistent-knowledge]], [[how-to-endless-harness-context-manager-skill-router]]): where those explain *why* skills work or fail mechanistically, this gives an adoption-triage SOP with a reference implementation. It also reinforces the recurring "silent failure" theme in our harness research ([[explanation-auditing-winner-critic-disagreement-silent-failures]], [[reference-swe-gate-review-constraint-compliance]]) — the scope condition is exactly the requirement-vs-test gap those notes keep surfacing.

## References
- Paper: https://arxiv.org/abs/2612.26833
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.26833
- Related: howto-agent-skill-effectiveness-ablation, how-to-wikiskill-compiling-agent-experience-into-persistent-knowledge
