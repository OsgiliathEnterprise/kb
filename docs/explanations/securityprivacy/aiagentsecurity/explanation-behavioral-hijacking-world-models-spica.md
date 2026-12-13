---
title: Behavioral Hijacking of World Models
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: Behavioral Hijacking of World Models (arXiv:2612.04135)'
source_url: https://arxiv.org/abs/2612.04135
date: 2026-12-03
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# Behavioral Hijacking of World Models

## Overview
Video-generative world models can synthesize realistic, physically plausible futures — but they can also generate **visually coherent futures that deviate from the conditioning instruction or control action**. This paper studies *targeted behavioral hijacking*: an attacker alters only the initial observation with an imperceptible perturbation and induces an attacker-specified behavior, while model weights and the original instruction/action sequence remain unchanged. The result: the initial observation is a security-critical interface of world models, even when everything else is protected.

## Problem Statement
World models are being used as planning substrates for agents (robotic manipulation, embodied AI, simulation-in-the-loop control). If a single perturbed frame at the start of a rollout can steer the entire generated future toward attacker-chosen behavior, then any pipeline that conditions on observed state inherits an attack surface that weight integrity and instruction filtering do not cover.

## Key Contribution
- **SPiCA (Semantic-Pixel Cascaded Attack)**: a two-stage framework — first align the model's semantic responses and denoiser predictions with the target behavior, then synthesize the adversarial input. No norm constraint is imposed on the perturbation.
- **BHBench**: a benchmark of **78 paired source-target behaviors** spanning language-conditioned robotic manipulation and action-conditioned gaming.
- Evidence that generated hijacked videos are not just visually wrong but *behaviorally executable*: when ViDAR's generated videos are executed in simulation through a frozen inverse-dynamics model, the target behavior still occurs at 71.8%.

## Results
- Targeted success rates: **76.9% on ViDAR**, **89.7% on ForgeWM**; **71.8% on ViDAR** under closed-loop simulation execution via a frozen inverse-dynamics model.
- On ViDAR, SPiCA exceeds the strongest baseline (VPH) by **41.0 percentage points** while reducing input mean squared error by **99.4%** — i.e., both more effective and less visible than prior attacks.
- Robustness findings: attacks transfer only weakly to a further-trained derivative model; **input resizing suppresses them**, although resizing-aware optimization partially restores effectiveness.

## Relevance to Our Domain
For agentic systems that plan against world-model rollouts (embodied agents, robotics, simulation-based policy evaluation), this reframes the *initial observation* as an input-validation boundary: whatever feeds the first frame — camera feeds, VNC captures, uploaded media — must be treated as untrusted. It extends the KB's agent-attack-surface coverage beyond prompt injection to the perceptual state channel, and the resizing-suppresses-attacks result is a concrete (partial) mitigation to test in pipelines.

## References
- Paper: https://arxiv.org/abs/2612.04135 (31 pages, 8 figures incl. supplementary)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.04135
