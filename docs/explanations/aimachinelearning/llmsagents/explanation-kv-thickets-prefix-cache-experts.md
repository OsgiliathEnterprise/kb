---
title: 'KV Thickets: Task Experts from Random Prefix-Cache Perturbations'
diataxis: Explanation
domain: ai-machine-learning
topic: llms-agents
source: 'arXiv: KV Thickets: Task Experts from Random Prefix-Cache Perturbations (arXiv:2612.37173)'
source_url: https://arxiv.org/abs/2612.37173
date: 2026-12-23
keywords:
- knowledge-base
- llms-agents
- ai-machine-learning
- explanations
---
# KV Thickets — Task Experts from Prefix-Cache Perturbations

## Overview

KV Thickets extends the Neural Thickets idea from weight space to key-value state space. Rather than creating a separate set of model weights for every candidate expert, it perturbs fixed-prefix KV states, keeps candidates that beat the baseline on labeled examples, and reuses those experts across inputs. The approach targets multi-task language-model-as-a-service systems where shared weights and batched evaluation matter.

## Problem Statement

Neural Thickets showed that many task-specific experts can exist around model weights, but loading candidate-specific weights is costly. The open question was whether KV states also contain dense expert populations and whether those experts can be searched and reused without repeated weight loading.

## Key Contribution

- Introduces independent random perturbations around given KV states as a search space for task experts.
- Selects candidates on labeled examples and reuses them across inputs.
- Enables batched evaluation of distinct experts while model weights remain shared.
- Provides a practical route toward expert-rich LMaaS serving, alongside Neural Thickets rather than instead of it.

## Technical Approach

The search protocol is conceptually simple: sample KV-state perturbations, evaluate candidates on labeled examples, retain those that outperform the baseline, and reuse the selected experts. Because candidates share the same weights, they can be evaluated in batches. The paper compares this protocol with Neural Thickets under matched search conditions; routing and deployment details should be read from the paper or its code.

## Results

- Mean expert density: **33.40% for KV Thickets versus 21.00% for Neural Thickets**.
- Selected KV votes improve task scores by **+3.45 points**, compared with **+5.15 for Neural Thickets**.
- Total search time is reduced by **28.5%** across seven models on the same seven tasks.
- Larger, stronger models show a similar trend toward denser expert populations.

## Relevance to Our Domain

This note connects model-level expert discovery with KV-cache and serving concerns. It is useful for understanding why prefix state can be a useful search space and why shared-weight batching can reduce LMaaS costs.

## References

- Paper: https://arxiv.org/abs/2612.37173
- Code: https://github.com/xxraincandyxx/KV-Thickets
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.37173
