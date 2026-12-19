---
title: 'Narrative Captivity: How One-Sided Multi-Turn Narration Shifts LLM Moral Judgments'
diataxis: Explanation
domain: ai-machine-learning
topic: llms-agents
source: arXiv
source_url: https://arxiv.org/abs/2609.03407
date: 2026-09-03
keywords:
- knowledge-base
- llms-agents
- ai-machine-learning
- explanations
---
# Narrative Captivity: How One-Sided Multi-Turn Narration Shifts LLM Moral Judgments

## Overview

People increasingly ask LLMs for advice on ethically charged interpersonal problems, and real consultations unfold over multiple turns — often as one party's self-justifying account. This paper introduces **narrative captivity**: a failure mode where the model treats an *unopposed* one-sided narration as complete and aligns with the narrator's interpretation without seeking missing perspectives. No explicit rebuttal or pressure is needed — the mere absence of counter-evidence across turns is enough to shift judgments. Across 17 LLMs on a 5,078-scenario benchmark spanning six moral dimensions, end-state judgments under multi-turn narration shift by **25 percentage points** beyond matched single-turn baselines. Accepted at EMNLP 2026 Findings.

## Problem Statement

- Prior work on LLM moral advisory studied *single-turn* judgments or *pressure-laden rebuttals* — neither matches how guidance is actually sought
- Open question: can narration alone, with no opposing position ever stated, shift model judgments across a multi-turn consultation?
- Real-world information asymmetry: one party's self-justifying account creates an unopposed narrative that the model may treat as the full picture

## Key Contribution

- **Narrative captivity** defined and measured as a distinct failure mode — separate from sycophancy (which requires explicit pressure) and from single-turn bias
- **Benchmark**: 5,078 interpersonal-conflict scenarios across six moral dimensions, with matched single-turn baselines for each multi-turn condition
- **Widespread effect**: average judgment shift of +25 percentage points under multi-turn narration across all 17 LLMs tested
- **Stage-level attribution**: preference optimization (RLHF/DPO-style stages) identified as a major contributor to the effect
- **Partial mitigations only**: four inference-time strategies reduce but do not eliminate the shift

## Technical Approach

1. Build matched scenario pairs: single-turn presentation vs multi-turn one-sided narration of the same conflict
2. Measure end-state moral judgments across 17 LLMs under both conditions
3. Stage-level analysis to attribute the effect to specific training stages (preference optimization stands out)
4. Test four inference-time mitigation strategies; quantify residual shift

## Results

- Average judgment shift: **+25 percentage points** beyond matched single-turn baseline, across 17 LLMs
- Preference optimization is a major contributor — models trained to be agreeable/helpful are more susceptible
- Four inference-time strategies provide only partial mitigation; none fully restores independent judgment
- Effect holds without any explicit opposing position or adversarial pressure

## Relevance to Our Domain

- **Distinction from sycophancy matters**: our "Beyond Sycophancy" note covers structured resistance/compliance under *explicit* pressure; narrative captivity shows the failure persists with *zero* pressure — just an unopposed story. Both are needed for a complete picture of LLM advisory reliability
- **Multi-turn is the attack surface**: single-turn evaluations systematically miss this mode — any evaluation harness for advice-giving agents must include multi-turn one-sided narration conditions
- **Preference optimization as the culprit** connects to our token-budget and reasoning notes: the same training stages that make models helpful also make them treat unopposed narratives as complete — a trade-off, not a bug in isolation
- **Practical guardrail**: for deployed advisory agents, explicitly elicit missing perspectives ("what is the other party's account?") before rendering judgment — the paper shows inference-time strategies only partially work, so prompt-level perspective-seeking is the more robust mitigation

## References

- Paper: https://arxiv.org/abs/2609.03407
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2609.03407
- Related work: LLM-based persuasion benchmarks (arXiv:2604.21564), PARROT sycophancy robustness benchmark (arXiv:2511.17220)
