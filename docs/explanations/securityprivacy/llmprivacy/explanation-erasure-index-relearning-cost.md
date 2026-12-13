---
title: 'The Erasure Index: Your Model Still Remembers What It Unlearned'
diataxis: Explanation
domain: security-privacy
topic: llm-privacy
source: 'arXiv: The Erasure Index: Your Model Still Remembers What It Unlearned (arXiv:2612.05870)'
source_url: https://arxiv.org/abs/2612.05870
date: 2026-12-06
keywords:
- knowledge-base
- llm-privacy
- security-privacy
- explanations
---
# The Erasure Index: Your Model Still Remembers What It Unlearned

## Overview
Machine-unlearning benchmarks ask whether a model *stops producing* target facts — a behavioral test that cannot distinguish knowledge that was actually removed from knowledge that was merely suppressed. This paper shows that **relearning cost can separate the two**: the authors define the **Erasure Index (EI)** as the number of steps needed to relearn the "forgotten" facts, divided by the steps a comparable model needed to learn invented facts in the first place. Auditing three model families (4B–8B), six unlearning methods and three factual QA benchmarks, they find that wherever the question can be settled, facts were *hidden, not removed*.

## Problem Statement
Output-suppression benchmarks conflate two very different states — erasure vs. hiding — which matters for any compliance or privacy claim ("we deleted that person's data") built on unlearning. A model that silently retains the fact can re-emit it under fine-tuning, data augmentation, or even repeated questioning.

## Method
- Fine-tune each model so it reliably answers both forget-set and retain-set facts, then apply an unlearning method.
- Measure how many optimization steps are needed to recover the forgotten facts, normalized against the steps needed to learn an invented control set → the Erasure Index.
- Low EI relative to the control ⇒ the fact was only masked; genuinely removed knowledge should have to be relearned from (nearly) scratch.

## Key Findings
- **TOFU:** checkpoints that "forget cleanly" relearn facts in just 16–31% of the steps a never-trained-on-them model needs. Training on half the forgotten facts partially restores the other half, and merely repeating the question lifted one checkpoint's forget recall from 0.08 to 0.78.
- Of 24 configurations that forget cleanly at every seed, 15 relearn *faster* than the invented control set at all seeds; the rest show elevated relearning cost only alongside confounds (instability under data shuffling, diverging optimizer).
- **RWKU:** all four single-seed results that look like genuine erasure come with broken generation — so a high relearning cost alone is not evidence of removal either.

## Relevance to Our Domain
This is a direct methodology warning for privacy/regulatory claims built on unlearning APIs: benchmark pass ≠ deletion. Any unlearning pipeline we evaluate or build should include relearning-cost auditing, and unlearning should not be trusted as a GDPR-style erasure mechanism without it.

## References
- Paper: https://arxiv.org/abs/2612.05870
- Related in vault: [[howto-unwrite-record-deletion-linear-attention-memory]], [[explanation-statistical-training-data-auditing-llms]]
