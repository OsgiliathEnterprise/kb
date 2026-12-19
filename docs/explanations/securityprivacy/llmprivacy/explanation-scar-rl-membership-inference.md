---
title: The Scar of RL — Membership Inference on RL Post-Trained Reasoning Models
diataxis: Explanation
domain: security-privacy
topic: llm-privacy
source: arXiv
source_url: https://arxiv.org/abs/2612.18954
date: 2026-12-14
keywords:
- knowledge-base
- llm-privacy
- security-privacy
- explanations
---
# The Scar of RL: Reading Which Prompts an RL Run Exposed To

## Overview

RL post-training (RLVR/GRPO-style) prompts are rarely disclosed, so auditors cannot tell whether the benchmark questions used to score a reasoning model were themselves part of the RL training pool — a contamination channel that silently inflates reported capability. Classical membership inference exploits *reduced loss on fixed target sequences*, a signal that does not exist in RL, where training optimizes rewards over model-generated trajectories. This paper's answer is SCAR: detect RL exposure from the **traces RL leaves in generated outputs** rather than in loss values.

## Problem Statement

Given a pool of candidate questions and black-box sampling access to a post-RL policy (responses + token log-probs, no weights/gradients/training data), rank questions by evidence that they were in the RL prompt set. Prior MIA methods (Min-kNN, PPL, Min-K%) were built for pretraining/SFT and behave unreliably — or near chance — in the RL regime.

## Key Contribution

- **15 measurable signatures of RL exposure**, organized into four axes (the SCAR acronym): **S**elf-sharpening (higher confidence in sampled continuations, e.g. lower-tail token likelihood), **C**ollapse (more consistent solution paths), **A**nswer saturation (more saturated verifier outcomes, "solved every rollout"), **R**ollout-sharpening (reduced variance across independent rollouts).
- **Label-free multi-axis aggregation**: eleven unsupervised aggregation rules tested; the default (SCAR-Cal, self-calibrated axis fusion) never relies on a single signature, which matters because signature magnitude varies wildly across models and tasks.
- Validated by controlled GRPO training of OLMo2-1B on GSM8K with 11 checkpoints: seen prompts drift toward higher confidence, concentrated paths, reliable answers, consistent rollouts — but unseen prompts move too, so the informative quantity is the *differential change between populations*.

## Results

| Metric | SCAR-Cal | Best single baseline |
|---|---|---|
| Mean ROC-AUC (8 model–dataset pipelines) | **0.764** | 0.673 |
| Worst-case AUC | 0.687 | 0.523 (Min-kNN) |

Baselines flip unpredictably across pipelines: Min-kNN is strong on ORZ/SimpleRL but near-random on DS-Math/AIME25; PPL shows the opposite pattern. SCAR-Cal is the only method clearly above chance in every setting.

## Context in the Field

This joins a fast-moving line on RL-stage contamination detection: ICLR 2026's Self-Critique probes RL-induced entropy/policy collapse (AUC gains up to ~30% over pretraining-era detectors, with the RL-MIA benchmark), and prior work showed RL-trained models (e.g. Open-Reasoner-Zero) can regurgitate RL training questions verbatim via chat-template prefix prompting. SCAR differs by being sampling-only, label-free, and signature-ensembled rather than entropy-probe-based.

## Relevance to Our Domain

For anyone in ML-Ops publishing or consuming reasoning-model benchmarks, RL contamination is an audit requirement, not a nicety: an unverifiable RL prompt pool means benchmark scores are unauditable. SCAR gives a practical black-box audit recipe (N rollouts per candidate question, 15 signatures, 4 axes, unsupervised fusion) usable against public checkpoints.

## References

- Paper: https://arxiv.org/abs/2612.18954
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.18954
- Related: Self-Critique / RL-MIA (ICLR 2026), Detecting RLVR Training Data (Min-kNN), "Extracting alignment data in open models" (arXiv:2510.18554)
