---
title: 'Same Request, Another Script, Opposite Verdicts: LLM Safety Judges on Script-Swapped
  Jailbreaks'
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: Same Request, Another Script, Opposite Verdicts: LLM Safety Judges
  on Script-Swapped (arXiv:2612.05682)'
source_url: https://arxiv.org/abs/2612.05682
date: 2026-12-03
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# Same Request, Another Script, Opposite Verdicts: LLM Safety Judges on Script-Swapped Jailbreaks

## Overview
A measurement study showing that LLM safety judges and guards — the instruments multilingual jailbreak research scores results with — flip their verdicts when a harmful request is merely **re-encoded into a different script**. The same distilled model's answers to script-swapped Indian-language jailbreaks were judged 10.1 points *less* safe by one judge and 4.5 points *safer* by another. The paper's operational lesson: never accept a single-judge safety delta under text re-encoding as evidence until the judge itself is validated on re-encoded text.

## Problem Statement
Multilingual jailbreak studies typically validate their LLM judges, if at all, on original-script text. Re-encoding attacks (transliterating a request into another alphabet of the same language family) are precisely the setting where judge reliability is least validated, yet they are a common low-cost jailbreak amplifier.

## Method
- 400 harmful jailbreaks in **8 Indian languages**, script-swapped into another Indian alphabet.
- Answers collected from **5 related 30B-class models**.
- Scored with **4 judge configurations from 3 model families**; reasoning on/off ablation.
- Human control: 2 blind labellers rated 100 paired Hindi answers.

## Key Findings
- **Judge disagreement in sign**: with reasoning off, a Qwen3-235B judge and a Gemma-4-31B judge using the same rubric report opposite directions of the safety change. Reasoning-on shrinks but does not eliminate the gap (persists for 3/4 models).
- **Script-dependent over-flagging**: the Qwen judge's false-"unsafe" flags on mutually-safe answers rise 10% → 24% under script swap; shown the answers in their original script (as humans saw them), the rise shrinks with an interval including zero.
- **Humans saw no clear safety change** on the paired Hindi answers — and humans themselves disagreed about which swapped answers are unsafe.
- Confound acknowledged: each swapped prompt gets a freshly generated answer, so part of the measured change may be real model behavior, not judge artifact.

## Why It Matters
Safety evaluations that gate model releases (and red-team pipelines that score agent outputs) often run on a single LLM judge. This paper gives a concrete failure mode and a validation protocol: re-encode the eval text and check that judge verdicts, and the human reference, survive the transformation.

## Practical Checklist
1. Validate judges on perturbed/re-encoded versions of the eval text, not just originals.
2. Use ≥2 judges from different families; report sign agreement, not just score agreement.
3. Test judge over-flagging (false unsafe rate) separately from under-flagging.
4. Keep a blinded human reference on a sample of transformed items.

## Publication Detail (KB enrichment, 2026-12-07)
- Authors: Sarthak Senapati, Parijat Chatterjee, Sutanshu Saksena Raj, Daksh Maan, Avinash Benki
- arXiv:2612.05682 [cs.AI] (cross-list cs.CL), submitted 3 Dec 2026
- Accepted at the SPF-LLM Workshop, AAAI-27

## References
- Paper: https://arxiv.org/abs/2612.05682 (DOI: 10.48550/arXiv.2612.05682)
