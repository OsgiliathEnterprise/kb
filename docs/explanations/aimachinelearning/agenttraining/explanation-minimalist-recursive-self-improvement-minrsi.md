---
title: 'Minimalist Recursive Self-Improvement: Autonomous Strategy Evolution and Its
  Stability Limits'
diataxis: Explanation
domain: ai-machine-learning
topic: agent-training
source: 'arXiv: Minimalist Recursive Self-Improvement: Autonomous Strategy Evolution
  and Its (arXiv:2612.07676)'
source_url: https://arxiv.org/abs/2612.07676
date: 2026-12-04
keywords:
- knowledge-base
- agent-training
- ai-machine-learning
- explanations
---
# Minimalist Recursive Self-Improvement: Autonomous Strategy Evolution and Its Stability Limits

## Overview

Does sustained reasoning improvement require ever more complex training designs, more training compute, and longer inference chains? This paper argues the opposite with **MinRSI**, a deliberately stripped-down recursive self-improvement recipe that matches — then beats — a heavily scaffolded pipeline at roughly **one-tenth the accelerator-hours**, while also mapping where autonomous strategy evolution becomes unstable.

## Experimental Setup

All work is on **Qwen2.5-Math-1.5B** trained on a fixed, predominantly K12 mathematics corpus. The baseline, **ScafRSI** (scaffolded supervised self-training), improves over 22 generations but slows as entropy contracts sharply. **MinRSI** removes all external scaffolds: it learns directly from the base model using only **binary answer verification**, **rank-32 LoRA**, and **Dr. GRPO** — no supervised warm-up, no distillation, no learned reward models.

## Key Results

- **Efficiency**: MinRSI matches ScafRSI's mean terminal accuracy in ~1/10 of its reported native accelerator-hours, and surpasses it after 15 generations in **under 30 A100-hours per text-only lineage** (three seeds).
- **Sampling**: uniform sampling is enough to sustain learning.
- **Token efficiency**: with no length rewards, internal token efficiency more than doubles; under a shared 3,000-token inference budget it **outperforms long-reasoning baselines** and rivals official Instruct, beating it on several benchmarks.
- **Transfer**: gains hold across 24 external mathematical views with generally modest non-mathematical degradation (though some domain-specific losses).

## Stability Limits: Programmatic Reasoning as a Transient Scaffold

The most striking behavioral finding: **Python code generation and simulated execution follow inverted-U trajectories** across seeds — tool use rises then falls while accuracy keeps rising. Forking matched R5 checkpoints into live Python training sustains tool invocation and improves tool-enabled accuracy, but **at a cost to tool-free performance**. Extending one online lineage to generation R17 reveals a **mirrored failure mode**: tool invocation rises while accuracy falls in both inference modes.

## Relevance to Our Domain

For the KB's agent-training and self-improvement notes, the headline lesson is that **sustained self-improvement can accompany reductions in complexity** — minimal verification-only RL can be more compute-efficient than scaffolded pipelines. The second lesson is methodological: **strategy utilization (e.g. "the model uses tools more") is not a monotonic proxy for reasoning capability**, so agent training dashboards based on tool-use rates can point the wrong way.

## References

- Paper: https://arxiv.org/abs/2612.07676
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.07676?fields=title,citationCount,year
