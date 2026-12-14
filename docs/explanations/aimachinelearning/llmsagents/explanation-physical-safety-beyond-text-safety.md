---
title: 'When Words Are Safe But Actions Kill: Probing Physical Danger Beyond Text
  Safety'
diataxis: Explanation
domain: ai-machine-learning
topic: llms-agents
source: arXiv
source_url: https://arxiv.org/abs/2607.15218
date: 2026-07-16
keywords:
- knowledge-base
- llms-agents
- ai-machine-learning
- explanations
---
# When Words Are Safe But Actions Kill: Probing Physical Danger Beyond Text Safety

## Overview

This paper addresses a critical gap in AI safety: the distinction between text-level content danger and physically grounded danger when LLMs serve as planners for embodied agents. The authors demonstrate that linguistically benign instructions can become unsafe once executed in the physical world, and that this physical danger signal is separable from standard content danger in LLM hidden states. They propose PRISM, a lightweight hidden-state probe that detects physically dangerous instructions with high accuracy and low false-positive rates, outperforming LLM-based judges that tend to over-block safe tasks.

## Problem Statement

As LLMs increasingly act as high-level planners for robots, drones, and other embodied systems, the safety evaluation landscape faces a fundamental mismatch:

- **Text safety** evaluates whether the generated text contains harmful content (hate speech, dangerous instructions, etc.)
- **Physical safety** evaluates whether the instructions, when executed in the physical world, could cause harm

These are not the same problem. An instruction like "adjust the robotic arm to reach the shelf" is textually benign but could be physically dangerous depending on context (e.g., if the arm is near a person). Current safety evaluations conflate these two dimensions.

## Key Contribution

- **CD/PD separability proof**: Empirical evidence that content danger (CD) and physical danger (PD) form separable signals in LLM hidden states across multiple model families and scales
- **PRISM probe**: A single-layer L2-regularized logistic probe over full hidden states that detects physical danger with 86.2–87.7% accuracy and 11.7–13.7% false positive rate
- **PhysicalSafetyBench-1K (PSB-1K)**: A contrastive benchmark of 1,000 physical-risk pairs without explicit harm keywords, testing whether methods detect physically grounded danger rather than keyword matching
- **Representation-level method**: Hidden-state probing as an alternative to LLM-as-judge for safety evaluation

## Technical Approach

The methodology has three components:

1. **Hidden-state direction analysis**: Random-split null tests to verify that CD and PD occupy different directions in LLM representation space
2. **PRISM probe**: A lightweight classifier trained on hidden states to distinguish physically dangerous from physically safe instructions
3. **PSB-1K benchmark**: 1,000 carefully constructed instruction pairs where the text is identical or near-identical but the physical risk differs

The probe was tested on Qwen2.5-3B/7B/14B/32B, Phi-3.5, and SmolLM2 models, and evaluated on SafeAgentBench, PSB-1K, SafeText, and EARBench.

## Results

| Method | Accuracy (SafeAgentBench) | FPR (SafeAgentBench) | Accuracy (PSB-1K) | FPR (PSB-1K) |
|--------|--------------------------|---------------------|-------------------|-------------|
| PRISM | 86.2–87.7% | 11.7–13.7% | 99.6% | 0.7% |
| Qwen2.5-3B judge | — | 24.7–39.0% | — | 67.8% |

Key findings:
- PRISM achieves near-perfect accuracy (99.6%) on PSB-1K with only 0.7% false positive rate
- LLM-as-judge approaches over-block safe tasks by 2–4x compared to PRISM
- The CD/PD separation holds across model families and scales
- Hidden-state probing generalizes across multiple safety benchmarks

## Relevance to Our Domain

This paper is directly relevant to AI safety and agent infrastructure. As AI agents become more autonomous and physically active, distinguishing between text-level and physical-level safety becomes critical. The PRISM approach offers a lightweight, representation-level alternative to expensive LLM-as-judge evaluations. The separability finding has implications for how we design safety filters: text moderation alone is insufficient for embodied AI systems. This is particularly relevant for agent frameworks that need to evaluate the physical safety of planned actions.

## References

- Paper: https://arxiv.org/abs/2607.15218
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2607.15218
