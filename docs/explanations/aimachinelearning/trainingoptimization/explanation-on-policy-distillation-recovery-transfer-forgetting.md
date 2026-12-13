---
title: Recovery, Transfer and Forgetting with On-Policy Distillation
diataxis: Explanation
domain: ai-machine-learning
topic: training-optimization
source: 'arXiv: Recovery, Transfer and Forgetting with On-Policy Distillation (arXiv:2612.13544)'
source_url: https://arxiv.org/abs/2612.13544
date: 2026-12-10
keywords:
- knowledge-base
- training-optimization
- ai-machine-learning
- explanations
---
# Recovery, Transfer and Forgetting with On-Policy Distillation

## Overview

On-policy distillation (OPD) — training a student on its *own* sampled trajectories under a teacher's token-level guidance — is now standard practice for merging expert models and building strong small models from large teachers. Yet practitioners had almost no empirical answer to three questions: how much of the teacher's skill does the student actually **recover**, do teacher skills **transfer** to domains nobody distils on, and does the student **forget** skills neither party covers? This paper runs a controlled study across two model families, three domains, RL and SFT teachers, and single/multi-teacher setups, and finds OPD far safer than the catastrophic-forgetting folklore suggests: >95% recovery, partial positive transfer, no systematic forgetting.

## Problem Statement

Post-training pipelines increasingly chain SFT, RL, and distillation stages, and each stage risks eroding capabilities acquired earlier. Off-policy distillation (on teacher-generated data) and SFT-style replay both have known failure modes; OPD's behavioural profile was characterised only anecdotally. Without knowing whether long OPD runs trade away unrelated skills, teams either under-train (leaving teacher expertise on the table) or over-train defensively.

## Key Contribution

- A **rigorous, realistic evaluation protocol** separating three measurable phenomena:
  - **Recovery** — regaining the teacher's expertise in the distilled domain;
  - **Transfer** — gaining teacher expertise in domains never present in the distillation data;
  - **Forgetting** — losing skills absent from both teacher and distillation data.
- Empirical findings, stable across settings:
  - Students **recover >95%** of teacher expertise; recovery is reached *early* and maintained.
  - Students **transfer** significantly (though partially) to unseen domains — without seeing a single prompt from them.
  - **No systematic forgetting** — longer OPD training does not degrade unrelated skills.
- Robustness checks: findings hold for **multi-teacher** distillation, **SFT teachers** (not just RL teachers), and **cross-size** distillation.

## Technical Approach

The study design crosses two model families × three domains × teacher type (RL-trained vs SFT-trained) × single- vs multi-teacher, tracking all three metrics against training steps. The step-dependence results are the actionable part: recovery saturates quickly, transfer keeps growing with additional steps, and the forgetting curve stays flat — meaning the usual "early-stopping to protect other skills" heuristic is unnecessary for OPD.

## Results

- Recovery: >95% of teacher expertise, plateauing early.
- Transfer: significant but partial gains on zero-shot domains.
- Forgetting: none detected systematically, even with extended training.
- Conclusion from the authors: OPD is **sample-efficient and robust**; practitioners can scale OPD compute without trading away other student capabilities.

## Relevance to Our Domain

Model-merge and specialist-ensemble pipelines (a common pattern in agent stacks and RLHF post-training at our scale) rely on OPD as the "combine experts" stage. This paper provides the missing safety evidence: longer OPD is not a hidden regression tax on unrelated capabilities, transfer is a free bonus, and recovery can be stopped early once it plateaus — a concrete budgeting rule for distillation runs.

## References

- Paper: https://arxiv.org/abs/2612.13544
- Related notes in topic: `explanation-tailroll-tail-aware-rollout-acceleration.md`, `explanation-arc-adaptive-rollout-control-llm-rl.md`
