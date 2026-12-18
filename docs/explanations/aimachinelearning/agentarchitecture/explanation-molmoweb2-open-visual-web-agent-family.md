---
title: MolmoWeb2 — Open Family of Visual Web Agents at Scale
diataxis: Explanation
domain: ai-machine-learning
topic: agent-architecture
source: 'arXiv: MolmoWeb2 (arXiv:2612.27067)'
source_url: https://arxiv.org/abs/2612.27067
date: 2026-12-18
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- explanations
---
# MolmoWeb2 — What Fully Open Web Agents Need to Be Competitive

## Overview
MolmoWeb2 is a family of fully open web agents that act on websites purely through screenshots and mouse/keyboard actions, released together with the complete training data and recipe (MolmoWeb Mix 2). Trained on roughly 10,000 hours of interaction data, the 4B and 8B models outperform prior open agents across five web benchmarks and approach — occasionally match — closed frontier systems, providing a transparent reference point for the "open vs closed" agent gap.

## Problem Statement
Closed web agents are improving rapidly, but the field cannot tell what actually drives their capability because no open agent matches them even in the small-model regime, and none of the open ones release data and recipe. Without a trustworthy open baseline, every capability claim is unattributable to data, scale, or training method.

## Key Contribution
- Fully open artifact chain: model checkpoints (4B/8B), the MolmoWeb Mix 2 data recipe, and training procedure for web agents.
- Screenshots-only, mouse/keyboard-only action interface — no DOM access, no bespoke APIs — keeping deployment general and portable.
- Verifiable supervision signals at scale: the data mixture is built around web environments and trajectories with checkable outcomes, enabling RL-style training rather than pure imitation.

## Technical Approach
The recipe combines curated web environments with large-scale trajectory collection, filtering toward verifiably successful interactions. Models are vision-language backbones fine-tuned for pixel-to-action policies; the paper ablates the contributions of data components across model scales, and evaluates embodied-transfer behaviour alongside the five web benchmarks.

## Results
- Consistently beats previous open agents on all five web benchmarks at both scales.
- Narrows the gap to closed frontier agents (e.g. UI-TARS-2, Qwen-3-VL-8B-Instruct, Hero-Gemini comparisons), with some results matching them.
- Improvements transfer to embodied benchmarks, suggesting the pixel-action training generalizes beyond the browser.

## Relevance to Our Domain
A key datapoint for the KB's agent-architecture line: it isolates *data scale with verifiable supervision* as the lever closing the open/closed gap in GUI agents. Relevant to anyone deciding between DOM-structured vs screenshot-only agent interfaces and to building internal RL pipelines for browser automation.

## References
- Paper: https://arxiv.org/abs/2612.27067
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.27067
- Related: explanation-lumas-agent-llm-sandbox-rl-training.md (agenttraining), reference-webforge-compositional-web-agent-benchmark.md
