---
title: System Prompt Extraction against Vision-Language Models
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: System Prompt Extraction against Vision-Language Models (arXiv:2612.05070)'
source_url: https://arxiv.org/abs/2612.05070
date: 2026-12-06
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# System Prompt Extraction against Vision-Language Models

## Overview
System prompts are treated as protected assets by VLLM service providers — they encode usage policies, behavioral shaping, and proprietary business logic prepended to user inputs at inference time. Until now, all known system-prompt extraction attacks operate purely in the text modality. This paper demonstrates that the visual channel is an unexplored, co-equal attack surface: because visual tokens are projected into the text embedding space, an image is a first-class input to the very decoder that processes the hidden system prompt, and text-only defenses simply do not look there.

## Problem Statement
Existing extraction attacks rely on malicious text queries that coerce disclosure. Deployed vision-language models accept images as decoder inputs with the same standing as text, so a defense that filters or monitors only the textual modality leaves an entire coercion channel unguarded — a gap no prior work had characterized or attacked.

## Key Contribution
- **First image-only system prompt extraction attack against VLLMs**, establishing the visual modality as a real extraction vector for deployed multi-modal systems.
- **DISPEL** (DIffusion-guided System Prompt Extraction via reinforcement Learning): adversarial image generation is formulated as a learned policy problem — a pretrained diffusion model is fine-tuned with LoRA under a reinforcement-learning objective to reliably elicit system-prompt leakage.
- **Semantic, not additive, adversarial signal**: the attack encodes its adversarial content in image *semantics* rather than pixel-level perturbations, which is precisely what lets generated images survive purification-based defenses that strip additive noise.
- Extensive evaluation across multiple VLLMs and datasets shows DISPEL significantly outperforms state-of-the-art text-based extraction baselines on exact-match metrics.

## Technical Approach
DISPEL treats "which image makes the model leak its system prompt" as a policy-learning problem instead of an optimization over pixels. A pretrained diffusion model is the action generator; RL rewards are shaped by how closely the model's output matches the hidden prompt; LoRA fine-tuning keeps the generator close to producing natural, undefendable images. Because the coercion lives in scene semantics, input-purification defenses (denoising, compression checks) have nothing to detect.

## Results
DISPEL successfully extracts hidden system prompts across multiple VLLMs and datasets, significantly beating text-based state-of-the-art baselines on exact-match metrics — and resisting purification defenses that stop perturbation-based attacks.

## Relevance to Our Domain
Expands the agent-security threat model for every KB note covering guardrails and input filtering: defenses for multi-modal agents must treat images as full-fidelity prompt channels, not as inert attachments. The semantic-vs-additive adversarial signal distinction is a general warning for any purification-style defense design.

## References
- Paper: https://arxiv.org/abs/2612.05070
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.05070
