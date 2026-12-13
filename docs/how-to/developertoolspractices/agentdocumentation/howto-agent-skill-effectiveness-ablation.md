---
title: What Makes an Agent Skill Effective? — Controlled Leave-One-Out Ablation of
  Skill Sections
diataxis: How-to Guide
domain: developer-tools-practices
topic: agent-documentation
source: 'arXiv: What Makes an Agent Skill Effective? — Controlled Leave-One-Out Ablation
  of (arXiv:2612.12725)'
source_url: https://arxiv.org/abs/2612.12725
date: 2026-12-09
keywords:
- knowledge-base
- agent-documentation
- developer-tools-practices
- how-to
---
# What Makes an Agent Skill Effective? — Evidence-Based Authoring Procedure

## Overview
Agent skills — short natural-language documents a coding agent reads before working — are published in bulk but written "by intuition." This paper runs the first controlled **leave-one-out ablation** of skill components: one skill per task with four sections (procedure, examples, validation, recovery advice), mechanically reduced to six conditions (full skill, four single-section omissions, no-skill baseline), evaluated over **1,728 fully logged runs** of Claude Haiku 4.5 and Claude Sonnet 5 in Claude Code.

## Problem Statement
Which parts of an agent skill actually improve task performance — and when is a skill worthless? Pass-rate deltas alone proved too coarse (≤6.9 points per section removal, unresolvable at 12 tasks), so the authors add trajectory measures to separate section effects.

## Procedure (how to write an effective skill, per the evidence)
1. **Supply the locating information first.** On SWE-bench Lite, a skill raised resolved rate from 30.6% → 88.9% (Haiku 4.5) and 80.6% → 100% (Sonnet 5), principally by directing the agent to the file that needs fixing. If your task description does not already name the affected component, the skill's highest-value content is telling the agent *where* to look.
2. **Include an ordered procedure, not just facts.** Removing the procedure section delayed the first edit to the target file more than removing any other section (p &lt; 0.001): the procedure is what converts a located defect into a repair. Write steps in execution order.
3. **Keep examples, validation, and recovery as supporting sections.** Individually each moves pass rate by at most 6.9 points at this sample size — useful but secondary to locating information + procedure.
4. **Verify actions are executable in the agent's environment.** Effectiveness depends on whether prescribed actions can actually be run in the agent's sandbox; prescribe only executable actions.
5. **Skip skills when the task is already grounded.** On purpose-built repositories whose issues already name the affected package, a skill had **no measurable effect** on success — don't pay the token cost where locating information is redundant.
6. **Budget for model capability honestly.** A weaker model *with* a skill outperformed a stronger model *without* one — authoring effort can substitute for model upgrades on locating-bound tasks.

## Validation & Recovery (evaluation guidance)
Measure trajectory metrics (time-to-first-target-edit), not just pass/fail: section effects invisible in 12-task pass rates separate cleanly in trajectories. Setup reference: 12 real SWE-bench Lite GitHub issues + 12 QuixBugs-seeded repositories, 6 trials per configuration.

## Results
| Setting | No skill | With skill |
|---|---|---|
| SWE-bench Lite, Haiku 4.5 | 30.6% resolved | 88.9% |
| SWE-bench Lite, Sonnet 5 | 80.6% resolved | 100% |
| QuixBugs repos (issue names package) | — | no measurable effect |

## Relevance to Our Domain
Turns skill/AGENTS.md authoring from folklore into an evidence-ranked checklist for our own skill library (~/code/skills) and agent configurations: lead with file-locating information, encode an ordered procedure, test with trajectory metrics, and stop writing skills for tasks that already identify their component.

## References
- Paper: https://arxiv.org/abs/2612.12725 (published 2026-12-08)
- Authors: Md Juhaer Adittya Pasha, Yash Ram Nimbalkar, Aishwarya Pramod Sawant, Parthosarothi Mahottam, Xiao Cheng
- Artifacts: SWE-bench Lite, QuixBugs, Claude Code with Haiku 4.5 / Sonnet 5
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.12725
