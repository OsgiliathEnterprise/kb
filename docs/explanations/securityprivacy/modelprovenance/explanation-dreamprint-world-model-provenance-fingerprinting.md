---
title: 'DreamPrint: Fingerprinting World Models for Provenance Tracing Across Fine-Tuning'
diataxis: Explanation
domain: security-privacy
topic: model-provenance
source: 'arXiv: Provenance Tracing for World Models (arXiv:2612.22953)'
source_url: https://arxiv.org/abs/2612.22953
date: '2026-12-15'
keywords:
- knowledge-base
- model-provenance
- security-privacy
- explanations
---
# DreamPrint: Provenance Tracing for World Models

*Jialu Zhang, Songqing Wang, Yuguang Nan, Ze Kang, Yuhan Wang, Jiaxin Bai, Xiaokai Wei, Changhong Cheng, Changhong He, Siheng Chen. arXiv:2612.22953 (cs.LG; cs.AI; cs.CV), submitted 2026-12-14.*

## Overview
World models — generative simulators that predict how environments evolve — are becoming critical safety-critical components for embodied and agentic AI, and are increasingly distributed through open-source repositories. Yet when a dangerous capability is found in a downstream world model, there is no infrastructure to answer the basic forensic question: *which upstream model did this come from?* DreamPrint is the first fingerprinting scheme for world-model provenance: it extracts a stability-ranked behavioral signature from a model's predictive dynamics and matches derived models to their upstream sources, even after fine-tuning.

## Problem Statement
LLM provenance tooling (watermarks, model fingerprints) assumes autoregressive text generation. World models differ fundamentally: their observable behavior is *future-state prediction*, and their weights are routinely redistributed without attribution and then fine-tuned, which destroys weight-level signals. Existing fingerprinting techniques from adjacent generative domains do not transfer because they don't exploit what is invariant in a world model — its learned dynamics.

## Key Contribution
- **First world-model fingerprinting scheme**, defining the fingerprint as the rank-ordered stability profile of the model's *representational dynamics* — how robustly its internal representations encode future-state prediction across scenarios.
- **Three-tier stability ranking**: probe scenarios are graded into universal / shared / exclusive tiers, so the fingerprint concentrates on behavior that survives downstream modification and ignores scenario-specific noise.
- Evaluation on established world-model families showing the fingerprint **survives fine-tuning** and discriminates derived models from independent ones at meaningful false-positive rates.

## Technical Approach
Instead of embedding marks (watermarking) or classifying weights, DreamPrint treats *what the model is good at predicting, and how stably*, as the identity. Probing across a scenario suite yields a dynamics-based stability profile; ranking scenarios by tier makes the profile robust: fine-tuning for downstream tasks tends to preserve universally-stable predictive competences while perturbing exclusive ones. Matching a suspect model against candidate upstreams then reduces to comparing stability profiles — an inference-only procedure that needs no training access and produces a defensible similarity signal for audits and takedowns.

## Results
- Fingerprint matching holds after fine-tuning of derived models — the regime where weight-based attribution fails.
- Derived vs. independent models separate cleanly at practical FPRs, supporting use in platform attribution and IP/enforcement workflows.

## Relevance to Our Domain
This opens a new branch of our model-provenance topic: from LLM watermarking (see "Are AI Watermarks Valid?" and the distortion-free watermarking notes) to **world-model attribution**, motivated by the same governance chain — release → unattributed redistribution → fine-tuning → deployment. As world models enter robotics/agent simulation pipelines, platform operators will need inference-only attribution that doesn't rely on cooperative watermarking; DreamPrint's stability-ranking approach is the first concrete answer and a useful contrast point against watermark-based schemes, which it notably complements by requiring nothing of the model's creator at training time.

## References
- Paper: https://arxiv.org/abs/2612.22953
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.22953 (not yet indexed at time of writing — paper is &lt;24h old)
- Related KB notes: Are AI Watermarks Valid?, distortion-free semantic watermarking (model-provenance topic)
