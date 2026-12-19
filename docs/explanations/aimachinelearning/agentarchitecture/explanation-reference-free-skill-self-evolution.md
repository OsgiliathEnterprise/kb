---
title: Reference-Free Skill-Based Self-Evolution for Professional Work
diataxis: Explanation
domain: ai-machine-learning
topic: agent-architecture
source: 'arXiv: Reference-Free Skill-Based Self-Evolution for Professional Work (arXiv:2612.13587)'
source_url: https://arxiv.org/abs/2612.13587
date: 2026-12-09
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- explanations
---
# Reference-Free Skill-Based Self-Evolution for Professional Work

## Overview
Chen, Boppana, Song, Khodabandeh, Peng, Sun, Luisier & Cai (arXiv 2612.13587, submitted 8 Dec 2026) ask whether skill-based agent self-evolution — which normally needs an external verifier to separate successful from failed trajectories — can work where success is **qualitative, implicit, and hard to verify**: professional office tasks. Their answer is **SkillOpt-GDP**, a fully reference-free pipeline that replaces ground-truth verifiers (and even explicit rubrics) with LLM-driven critique, skill generation, and update validation.

## Problem Statement
Existing self-evolution methods assume someone can grade outcomes. For many real-world professional tasks nobody can: there is no checker, no reference answer, and success criteria are implicit. The open question is whether the evolution loop closes at all when the grader is itself an LLM.

## Technical Approach
SkillOpt-GDP adapts SkillOpt into three LLM-run stages, with no ground-truth verifier and no rubrics:
1. **Critique** — LLMs critique agent trajectories to identify what worked and what failed.
2. **Skill generation** — candidate skills are drafted from the critiques.
3. **Validation** — LLMs validate proposed skill updates before they enter the skill library.

To diagnose *when* this works, the authors introduce **GDPJudgeBench**, a diagnostic benchmark for the two judgment-heavy stages: trajectory critique and update validation.

### Mechanism details (from the paper)
- **Outcome-free trajectory critique**: without outcome labels, every rollout is analyzed from *both* success and failure perspectives — the LLM separately identifies effective behaviors to preserve/generalize and ineffective behaviors to correct/avoid; both critique streams feed skill-document updates (guidelines or sector-specific knowledge).
- **LLM-based pairwise validation**: candidate skills are executed on held-out tasks and an LLM judge compares the resulting trajectories/deliverables against the current best skill — no rubrics. To mitigate positional bias, each pair is judged in **both presentation orders**, aggregated to a score of 1 / 0.5 / 0 (win / tie / loss); the update is retained only if the **mean score across held-out tasks ≥ 0.5**, otherwise deferred to epoch-level reflection.
- **Critique quality metric (NGC)**: rewards coverage of ground-truth rubric criteria the agent fails while penalizing contradictory guidance. At the occupation level, NGC correlates significantly with downstream skill-evolution gain (r = 0.31, p ≈ 1.7×10⁻⁸ over 316 critique×occupation pairs, 1,752 task evaluations). On GDPJudgeBench, Claude Opus 5 achieved the best critique recall (88.2%) and Gemini 3.1 Pro the best precision (80.1%) — ordering varies by agent backbone, so NGC captures an important but not complete dimension of critique quality.

## Results
- On **GDPval** professional tasks: SkillOpt-GDP improves weighted rubric scores by **up to +5.0 absolute points**.
- **Transfer**: skills learned on GDPval carry to unseen **JobBench** tasks with gains of **up to +4.3 points** — the evolved skills are not benchmark-specific.
- **Diagnostic findings**: *critique quality* determines how useful candidate skill updates are, and *validation quality* determines whether updates are retained correctly.
- **Headline conclusion**: reference-free skill evolution is feasible, but **LLM self-verification is the key bottleneck** for scalable agent self-evolution.

## Relevance to Our Domain
Our agent stack depends on reusable, curated skills; this paper establishes that skill libraries can bootstrap themselves even where nobody can grade the work — and, equally important, localizes the failure risk to the judge stages. Any self-evolving skill pipeline we build should invest its budget in critique/validation reliability (cf. GDPJudgeBench-style diagnostics) rather than in the generation step.

## References
- Paper: https://arxiv.org/abs/2612.13587
- Predecessor: SkillOpt — Executive Strategy for Self-Evolving Agent Skills: https://arxiv.org/abs/2605.23904
- Related: [[explanation-coverage-guided-self-evolution-agent-skills]], [[explanation-agent-skills-go-stale]]
