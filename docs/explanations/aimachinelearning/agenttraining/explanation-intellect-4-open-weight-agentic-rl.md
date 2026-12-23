---
title: 'INTELLECT-4: Open-Weight Agentic RL for Long-Horizon Tasks'
diataxis: Explanation
domain: ai-machine-learning
topic: agent-training
source: 'arXiv: INTELLECT-4: Open-Weight Agentic RL for Long-Horizon Tasks (arXiv:2612.35428)'
source_url: https://arxiv.org/abs/2612.35428
date: '2026-12-23'
keywords:
- knowledge-base
- agent-training
- ai-machine-learning
- explanations
---
# INTELLECT-4 — Open-Weight Agentic Post-Training with a Unified Stack

## Overview

INTELLECT-4 is a 284B-parameter Mixture-of-Experts model post-trained from DeepSeek-V4-Flash-Base. Prime Intellect presents a unified stack covering agentic data generation, supervised fine-tuning, asynchronous reinforcement learning, and evaluation. The model is trained natively inside `prime-agent`, where it behaves as a recursive language model: it writes Python in a persistent kernel, calls tools from code, compacts context beyond the context window, and delegates subtasks to sub-agents.

The central message is that agent capability depends on co-designing post-training data, environments, agent harnesses, and RL infrastructure together, rather than treating the model weights as an independent artifact.

## Problem Statement

Open-weight models often struggle with long-running agentic work because the training data, execution environment, and harness are optimized separately. A strong base model does not automatically produce a strong agent, and external harnesses may not exploit capabilities learned during training.

## Key Contributions

- A 284B-parameter MoE model with open weights, post-trained from DeepSeek-V4-Flash-Base.
- A unified pipeline for data generation, SFT, asynchronous RL, and evaluation.
- Open release of the core stack: `prime-rl`, verifiers, and `prime-agent`.
- Native recursive-language-model behavior inside `prime-agent`, including persistent code execution, tool use, context compaction, and sub-agent delegation.
- Evaluation across 14 agentic benchmarks spanning coding, knowledge work, and frontier environments.

## Technical Approach

The asynchronous RL stage ran for 1,130 steps over 9.5 days on 456 B200 GPUs. Training inside `prime-agent` is intentional: the model learns to operate natively as an RLM instead of relying on an external harness to expose agentic behavior. The released weights and stack allow the training and evaluation pipeline to be inspected and reused.

## Results

- INTELLECT-4 outperforms DeepSeek-V4-Flash-0731, post-trained from the same base model, on 13 of 14 suites.
- It ranks first overall and on seven individual suites among six evaluated open-weight models.
- It defines the overall score-versus-inference-cost Pareto frontier in the reported evaluation.
- In cross-harness evaluations with weights held fixed, native RLM operation inside `prime-agent` places it at the top of the pass-rate-versus-cost frontier over external harnesses.

## Relevance to Our Domain

This is directly relevant to agentic model training and open-weight model releases. It provides a concrete example of model–harness co-training and documents the scale and infrastructure used for asynchronous RL.

## References

- Paper: https://arxiv.org/abs/2612.35428
- DOI: https://doi.org/10.48550/arXiv.2612.35428
- Model weights: https://huggingface.co/PrimeIntellect/INTELLECT-4
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.35428
