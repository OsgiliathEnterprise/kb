---
title: 'EvoFoundry: Turning Experience into Enterprise Agent Capability'
diataxis: Explanation
domain: ai-machine-learning
topic: self-improving-models
source: 'arXiv: EvoFoundry: Turning Experience into Enterprise Agent Capability (arXiv:2612.06629)'
source_url: https://arxiv.org/abs/2612.06629
date: 2026-12-07
keywords:
- knowledge-base
- self-improving-models
- ai-machine-learning
- explanations
---
# EvoFoundry: Turning Experience into Enterprise Agent Capability

## Overview
Enterprise agents should get better the longer they run: failures must improve the next attempt, and accumulated verified experience should eventually strengthen the model itself. EvoFoundry is a two-stage framework connecting these two timescales of learning — **fast, parameter-free lesson-driven retry** and **slow, batch experience-to-LoRA consolidation** — evaluated on Terminal-Bench 2.0.

## Problem Statement
Production agents currently learn, at best, ad hoc. There is no standard pipeline that (a) converts a failed trajectory plus its feedback into an immediate retry advantage, and (b) periodically distills curated successful and corrective trajectories into the model weights — while keeping both mechanisms complementary rather than redundant.

## Key Contribution
- **Experience-guided execution** (stage 1): a failed trajectory and its feedback are converted into a *lesson*, and the agent retries with **unchanged model parameters**.
  - GPT-5.6-sol success on Terminal-Bench 2.0: **76% → 86%**; GPT-6.1-sol: **80% → 92%**.
- **Experience consolidation** (stage 2): selected verified successful and corrective trajectories are accumulated and used for **batch low-rank adaptation (LoRA)**, aiming to make good behavior available on the *first* attempt.
  - Across three selected Qwen checkpoints, LoRA raises initial success by **2–4 percentage points**.
- **The two mechanisms compound**: LoRA + failure-guided retry yields the highest within-model success rates (68%, 74%, 56% on the three Qwen checkpoints).
- Honest scoping: results are **single-run, in-domain development results** with assisted lesson preparation and checkpoint selection on the same tasks; fully autonomous learning over repeated production cycles is stated as the remaining deployment objective.

## Technical Approach
Stage 1 keeps a trajectory→lesson converter in the execution loop: on failure, feedback (test outcomes, environment signals) is summarized into guidance prepended to a fresh attempt — no weight updates, immediately deployable. Stage 2 runs offline: a curation filter selects verified successes and corrective trajectories, then a batch LoRA training pass folds that experience into the base model. The design deliberately separates the *retrieval/guidance* pathway (per-episode) from the *capability* pathway (per-cycle).

## Results
Retry-with-lessons: +10 pp (GPT-5.6-sol) and +12 pp (GPT-6.1-sol) on Terminal-Bench 2.0. Consolidation: +2–4 pp initial-attempt success on Qwen checkpoints; combined configuration best in all three. Caveats as above (assisted curation, single runs, same-task selection).

## Relevance to Our Domain
- A concrete reference architecture for the KB's self-improving-agent track: it operationalises the "memory first, weights later" split that also underlies skill-compilation approaches (see [[explanation-skillrsi-prefab-skill-orchestration]]) — experience can guide execution *before* retraining, and be consolidated into weights *once curated into examples*.
- The measured LoRA gain (+2–4 pp) vs. retry gain (+10–12 pp) is a useful calibration point: cheap lesson-driven retry currently outperforms modest fine-tuning, arguing for investing in trajectory curation before retraining pipelines.
- Enterprise-relevant framing (auditability of lessons, checkpoint selection) matches our agent-ops concerns.

## References
- Paper: https://arxiv.org/abs/2612.06629 (v1, submitted 2026-12-03; Jielin Qiu et al., 15 authors incl. Silvio Savarese, Huan Wang)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.06629?fields=citationCount,year
- Related in vault: [[explanation-scode-verified-experience-shared-skills]], [[explanation-skillrsi-prefab-skill-orchestration]]
