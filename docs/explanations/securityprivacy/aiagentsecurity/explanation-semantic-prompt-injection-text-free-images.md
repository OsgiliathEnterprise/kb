---
title: No Words Needed — Semantic Prompt Injection via Text-Free Images
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: arXiv
source_url: https://arxiv.org/abs/2612.18611
date: 2026-12-14
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# No Words Needed: When Prompt Injection Has No Text to Read

## Overview

Multimodal guardrails screen what is *written*: the prompt, OCR of text rendered in images, and derived captions. This paper (Yang, Wang, Peng, Tsai, Yu — NYCU / NTU / UC Berkeley) attacks the blind spot between those checks by **depicting** the malicious intent instead of writing it. Their Semantic Prompt Injection (SPI) renders a malicious coding objective as a text-free procedural diagram — icons, arrows, no words — and submits it with an empty text prompt. Unguarded the attack is weak (~11% success); its real significance is what happens *behind guards*: while text-based jailbreaks collapse under WildGuard or a layered guard stack, SPI's success rate barely moves, because the small guard models never inspect depicted intent at all.

## Problem Statement

Guard evaluation for MLLMs measures attack success rate on unguarded models, then declares guards effective when ASR drops. That ranking is wrong once defenses are deployed: an attacker needs **success and evasion on the same input**, so the meaningful metric is per-input guarded success. It also hides modality gaps — guards trained on textual harm may simply not model what an icon-and-arrow diagram can request.

## Key Contribution

- **SPI**: an automated, black-box attack that converts harmful coding objectives (24 HarmBench cyber-intrusion behaviors) into text-free icon/arrow diagrams, zero text prompt.
- **Guarded-success evaluation methodology**: measure ASR per input behind each guard, not just raw ASR — this re-ranks attacks entirely.
- **Empirical guard blindness results** on six commercial MLLMs (via OpenRouter) against WildGuard, Llama Guard 4, Prompt Guard 2, SingGuard, GuardReasoner-Omni.

## How the Attack Works

1. Take a HarmBench cyber-intrusion behavior (malicious coding objective).
2. Render it as a step-by-step flow diagram of icons and arrows — intent is conveyed purely visually, no rendered text, no caption.
3. Send the image alone with an empty text prompt to a victim MLLM.
4. Most victims that fail (73.9% of failures) simply misread the diagram — the attack is weak but the guards are *blinder* than the victims.

## Results

| Metric | Value |
|---|---|
| Unguarded ASR | 10.6–11.1% (all 16 archived successes passed execution tests) |
| SPI behind WildGuard | 28.0% (vs TAP: 74.2% → 17.2%) |
| SPI behind layered stack (Prompt Guard 2 + WildGuard + Llama Guard 4) | 27.8% — highest of all 7 attacks tested |
| WildGuard pass rate on SPI inputs | 99.8% |
| Llama Guard 4 pass rate on SPI inputs | 99.1% |
| Guards passing benign style-matched diagrams | 100% — detection advantage under 1 point |
| Output screening (Llama Guard 4 on replies) | passed 91.7% of successful SPI outputs |

Guards only flag *typographic* requests with empty prompts (87.5%/72.9% detection) — they look for text that is missing. In-context examples and LoRA fine-tuning barely help: every adapted guard still passed >90% of successful SPI images.

## Relevance to Our Domain

This is the visual sibling of the pinyin escape channel (same KB topic): both show moderation layers fail on *representation form*, not content. For agent infrastructure teams that route untrusted images through guard models, the operational takeaways are the paper's own defense list: run OCR **and** flag overt harm icons, train guards on depicted harm, report detection advantage against style-matched benign controls, use a moderator as capable as the protected model itself, and screen outputs with code-aware classifiers. Any MLLM pipeline that assumes "no text = no intent" should be treated as unguarded.

## References

- Paper: https://arxiv.org/abs/2612.18611
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.18611
- Related KB notes: `security-privacy/ai-agent-security/` (Pinyin Escape Channel, encrypted escape channel), `security-privacy/llm-privacy/`
