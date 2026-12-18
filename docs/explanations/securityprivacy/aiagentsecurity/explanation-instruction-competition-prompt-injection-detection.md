---
title: Instruction Competition — Behavior-Guided Attention Signals for Prompt-Injection
  Detection
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: Instruction Competition: Behavior-Guided Attention Signals for Hierarchy-Aware
  Prompt-Injection Detection (arXiv:2612.29076)'
source_url: https://arxiv.org/abs/2612.29076
date: 2026-12-18
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# Instruction Competition — Reading How a Model Resolves Competing Authorities

## Overview
Li et al. (AAAI 2027) observe that when a system instruction and a lower-priority request conflict, **wording alone is unreliable evidence**: the same sentence may be authorized action, quoted data, or an active task redirect depending on context. Their key empirical handle: a tiny perturbation at decoding can flip the response from the system-specified task to the lower-priority request — proving both behaviors were *behaviorally available* and the model silently chose one. They name this phenomenon **Instruction Competition** and turn it into a detection signal.

## Problem Statement
Prompt-injection detectors mostly classify *text* (input-side classifiers, perplexity, string heuristics) or read attention scores without behavioral grounding. But the decision that matters — whether a losing instruction was merely quoted as data or actively suppressed and then followed — is a property of the model's internal authority resolution, not of surface wording. Existing attention-based detectors (e.g., Attention Tracker-style methods) are not trained against the behavior they claim to measure.

## Key Contribution
- **Controlled competitions as a measurement tool**: by running controlled instruction conflicts and perturbing decoding, the authors rank each model's attention routes by how well those routes *preserve the behavioral shift* — i.e., the routes that causally track which instruction wins. The ranking is frozen and reused downstream (no per-input training).
- A **factorized, hierarchy-aware detector** that scores two separable questions on selected routes: (1) *can this candidate act?* (actionability) and (2) *would following it conflict with the system contract?* Combining the factors distinguishes actionable conflicts from benign inputs.
- Results: **0.983 balanced accuracy with zero false positives on the test set** for hierarchy-aware detection; **0.946–0.978 balanced accuracy** on standard prompt-injection detection across **nine backbones**. Ablations (system-clause grounding, semantic-witness localization, targeted intervention) show the signal localizes the relation controlling the response and can be steered.

## Technical Approach
Run controlled instruction competitions → select attention routes that best explain behavioral flips → freeze the route ranking → compute actionability and contract-conflict factors from those routes on new inputs → combine into a binary decision. Because routes are selected against behavior rather than text labels, the same signal transfers across models and across injection phrasings.

## Results
See Key Contribution; the headline is near-perfect hierarchy-aware detection (0.983 BA, 0 FPR on test) and strong cross-backbone standard PI detection (0.946–0.978 BA), positioning behavior-guided route selection above purely text-based and ungrounded attention methods.

## Relevance to Our Domain
Agent runtimes execute untrusted tool output and web content beside privileged system prompts — exactly the "two-factor" situation this detector models (candidate *can* act × conflicts with contract). It offers a defense-in-depth layer that is model-internal rather than another text filter, and its factorization maps cleanly onto agent-gateway decisions about which content may drive tool calls.

## References
- Paper: https://arxiv.org/abs/2612.29076 (AAAI 2027)
- Context: Attention Tracker (Dumitru et al.) and AttnDA — prior attention-based PI detectors at ~0.94–0.95 AUROC, the baseline family this behavior-grounded approach targets.
- Related vault note: negotiation-based-attacks-lm-agents (same directory) — the complementary attack side.
