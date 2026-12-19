---
title: Second Opinions or Echoes? Measuring Shared Errors Across LLM Peer Review Stages
diataxis: Explanation
domain: ai-machine-learning
topic: multi-agent-systems
source: 'arXiv: Second Opinions or Echoes? Measuring Shared Errors Across LLM Peer
  Review Stages (arXiv:2612.05742)'
source_url: https://arxiv.org/abs/2612.05742
date: 2026-12-03
keywords:
- knowledge-base
- multi-agent-systems
- ai-machine-learning
- explanations
---
# Second Opinions or Echoes? Measuring Shared Errors Across LLM Peer Review Stages

## Overview
A large-scale test of the assumption behind multi-LLM "committee" designs: that several model reviewers behave like independent reviewers. Using **1,404 submissions to six ML conferences (2021–2025)** and recorded human judgments across four stages (independent review, rebuttal, discussion, area-chair decision), the study shows panels of up to **eight LLMs from different model families** behave like a much smaller, strongly correlated human panel — and their shared errors survive the whole review cycle.

## Key Numbers
- Individual LLM scores agree with human reviewers about as well as humans agree with each other (Kimi K3 strongest).
- An **8-LLM panel scores only as well as 2.4–3.0 human reviewers**: pooled, they still miss **33–47%** of human-raised weaknesses.
- LLM scoring errors are **2–4× more correlated** than human reviewers' errors.
- Across rebuttal, discussion and the AC decision, reviewers move together — shared errors persist through every stage.
- Six tested remedies (model diversification, highlighting missed weaknesses, conformity discouragement…) **none** restored independent judgment while also improving panel scoring.

## Interpretation
Ensembling across model families is not ensembling across independent minds: shared pretraining data and objectives create a correlated-error structure that panel size cannot average away. The committee metaphor from human peer review (independence + cross-correction) does not transfer to LLM panels; instead they act as echo chambers whose mistakes are laundered into the final decision.

## Design Guidance for Multi-Agent Systems
1. **Count effective panel size, not nominal**: measure error correlation between agents; 8 correlated agents ≈ 2.5 independent ones.
2. Correlated-error panels are useful for **surfacing concerns** (recall on weaknesses), not for **scoring** without a human in the loop.
3. Interaction stages (discussion, rebuttal) amplify rather than correct shared errors — if you need independence, isolate agent contexts, don't let them converse.
4. Treat published panel remedies as ineffective until they beat the correlation baseline.

## Artifacts
The authors release review traces, code, and human annotations of the weaknesses LLM reviews miss — directly reusable as a correlation benchmark for agent panels.

## Publication Detail (KB enrichment, 2026-12-07)
- Authors: Yuxiang Wei, Sherry Ruan, Liwei Jiang, Qizhen Lan, Jonas Mueller
- arXiv:2612.05742 [cs.CL] (cross-list cs.MA), submitted 3 Dec 2026, CC BY 4.0
- DOI: 10.48550/arXiv.2612.05742

## References
- Paper: https://arxiv.org/abs/2612.05742
