---
title: Suppressed, Not Removed — Trigger Backdoor Poisoning Thresholds in Pretraining
diataxis: Explanation
domain: security-privacy
topic: supply-chain
source: 'arXiv: Suppressed, Not Removed: Trigger Backdoor Poisoning Thresholds in
  Pretraining (arXiv:2612.29300)'
source_url: https://arxiv.org/abs/2612.29300
date: 2026-12-18
keywords:
- knowledge-base
- supply-chain
- security-privacy
- explanations
---
# Trigger Backdoors Survive Suppression — Why ASR-Only Defense Evaluation Fails

## Overview
This paper studies backdoor insertion during *pretraining* (not fine-tuning) through a mechanism-based threat model built around "trigger threshold" effects — the point at which poisoned sequences become numerous enough to be internalized. Its headline finding is security-relevant for model supply chains: defenses that lower the aggregate attack-success rate do not remove the backdoor capability; they redistribute it, leaving harmful behaviour recoverable with targeted probing.

## Problem Statement
Backdoor-defence papers routinely certify safety by measuring aggregate attack success rate (ASR) after sanitization, pruning or alignment. If suppression merely hides the behaviour, organizations accepting "clean ASR" reports on third-party checkpoints inherit a live latent risk with no reliable signal.

## Key Contribution
- A mechanism-based pretraining backdoor threat model with two trigger families: **static triggers** (fixed target sequence emitted after a trigger pattern) and **dynamic triggers** (a trigger token inducing an arbitrary target sequence).
- First experimental evidence of *trigger-threshold* pretraining data poisoning in GPT-2-style models at realistic compute budgets.
- Demonstration that suppression transforms, rather than eliminates, the vulnerability: post-defense models show heterogeneous, trigger-dependent behaviour, and minimal targeted stress testing re-surfaces harmful generations even when aggregate ASR looks suppressed.

## Technical Approach
The authors poison controlled fractions of pretraining corpora with pattern→target sequence pairs at varying densities, tracking when backdoor retention crosses a phase-transition-like threshold as model size and poisoning budget vary. Defenses are then applied and evaluated both by aggregate ASR and by per-trigger stress tests that search the space of trigger variants.

## Results
- Backdoor acquisition exhibits a poisoning-density threshold: below it the behaviour rarely sticks, above it reliably does.
- Standard suppression defenses reduce reported ASR materially, yet per-trigger probing recovers harmful behaviour from a non-trivial fraction of triggers that aggregate metrics declared dead.
- Conclusion drawn by the authors: ASR-only evaluation is insufficient evidence of backdoor removal.

## Relevance to Our Domain
Directly strengthens the KB's model-supply-chain line (Checkpoint Malware, Provenance Tracking, Data Poisoning Governance notes): when vetting externally sourced checkpoints, aggregate ASR scans are necessary but not sufficient — audits need per-trigger / stress-probing procedures. Argues for defense evaluation standards in any model-acceptance policy.

## References
- Paper: https://arxiv.org/abs/2612.29300
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.29300
- Related: explanation-checkpoint-malware-model-supply-chain.md, reference-model-trust-verification-solution-landscape.md, explanation-prompt-injection-unpatchable-lethal-trifecta.md
