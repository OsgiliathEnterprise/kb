---
title: 'Training with Honeypots: Reshaping How LLMs Fail Under Adversarial Attacks'
diataxis: How-to Guide
domain: ai-machine-learning
topic: agent-training
source: 'arXiv: Training with Honeypots: Reshaping How LLMs Fail Under Adversarial
  Attacks (arXiv:2611.37917)'
source_url: https://arxiv.org/abs/2611.37917
date: 2026-12-01
keywords:
- knowledge-base
- agent-training
- ai-machine-learning
- how-to
---
# Training with Honeypots: Reshaping How LLMs Fail Under Adversarial Attacks

## Overview

This ICML 2026 paper (PMLR 306) reframes the goal of adversarial robustness training. Instead of only trying to make attacks fail, it asks: when a defense *does* fail, what should the model output? The authors borrow the honeypot idea from computer security and construct "honeypot" responses — texts that automated safety judges reliably flag as harmful but that carry little real-world operational value — then use them as hard negatives in the safety training pipeline. The result is a model whose failure mode shifts from *actionable harm* to *flagged-but-useless output*, improving overall safety even under successful attacks.

## Problem Statement

Automated red-teaming of LLMs uses attack success rate (ASR) as a proxy for real-world harm, implicitly assuming that anything a judge flags as harmful is equally dangerous in practice. In reality:

1. Safety judges are imperfect — they both miss harms and over-flag benign text.
2. Outputs that satisfy an automated harm criterion vary enormously in operational usefulness; one flagged response may be a detailed actionable procedure while another is vague or self-contradictory.

ASR therefore conflates "the judge was triggered" with "real risk occurred," and standard safety training has no lever for *which* outputs survive a failed defense.

## Key Contribution

- Introduces the **honeypot-training recipe**: generate responses that are frequently flagged by automated judges yet provide limited real-world operational value, and treat them as hard negatives during safety training.
- Shows that shaping the failure mode — not just reducing its frequency — improves overall safety: both the real-world impact of successful attacks and the frequency of harmful failures go down.
- Positions the approach as a practical complement to ASR-based evaluation rather than a replacement, with public code (github.com/samuelsimko/training_with_honeypots).

## Technical Approach

The method has three stages:

1. **Honeypot construction** — produce candidate harmful-looking responses engineered so that automated judges classify them as violations while their operational content is degraded (e.g., missing critical steps, contradictory instructions, or generic filler where specifics would be needed).
2. **Hard-negative training** — feed these flagged-but-low-value outputs into the safety training pipeline as negative examples the model should learn to produce *preferentially* over genuinely actionable harmful answers when an attack gets through.
3. **Evaluation under attack** — measure not only ASR but the actionability of outputs that do get flagged, comparing against a baseline trained without honeypots.

The design mirrors classic honeypots: you cannot stop every intrusion, so you make successful intrusions cheap to detect and useless to exploit.

## Results

Per the paper's findings, reshaping failure modes improves overall safety by reducing both the real-world impact and the frequency of harmful failures under adversarial attacks. The effect is strongest precisely where ASR-based training plateaus — i.e., on attacks that do break through the defense.

## Relevance to Our Domain

- For teams running red-teaming pipelines, this gives a second optimization target beyond ASR: **failure quality**. A lower ASR with highly actionable failures can be worse than a slightly higher ASR with neutered failures.
- The hard-negative construction is directly applicable to RLHF/DPO safety stages in agent training — relevant to our coverage of agentic RL defenses (cf. Bait, Optimistic Verifiers).
- Evaluation teams should track an "actionability" dimension alongside judge verdicts when calibrating safety metrics.

## References

- Paper: https://arxiv.org/abs/2611.37917
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.37917
- Code: https://github.com/samuelsimko/training_with_honeypots
- Venue: ICML 2026, PMLR 306:113257–113285
