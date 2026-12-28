---
title: Utility-Guided Knowledge Sharing for Efficient and Privacy-Preserving Edge-Cloud
  Collaboration
diataxis: How-to Guide
domain: security-privacy
topic: federated-learning
source: 'arXiv: Utility-Guided Knowledge Sharing for Efficient and Privacy-Preserving
  Edge-Cloud Collaboration (arXiv:2612.41260)'
source_url: https://arxiv.org/abs/2612.41260
date: 2026-12-27
keywords:
- knowledge-base
- federated-learning
- security-privacy
- how-to
---
# Utility-Guided Knowledge Sharing for Efficient and Privacy-Preserving Edge-Cloud Collaboration

## Overview
DUPLEX shares knowledge from private edge models with a cloud LLM while controlling utility, privacy, and communication. A lightweight proxy is distilled on each client; an upload controller chooses useful parameter updates within a budget, and the cloud reconstructs the proxy and teacher set for training.

## Problem Statement
Edge devices have private local knowledge that could improve a cloud LLM, but directly sharing model updates can expose information and consume substantial communication capacity. Optimization must therefore consider three objectives together rather than treating privacy as a post-processing step.

## Key Contribution
- **Dynamic subspace selection** for distilling a local small language model into a lightweight proxy.
- A second-order criterion that accounts for curvature and privacy noise when deciding whether updating more parameters is worthwhile.
- A controller that predicts loss changes under a cumulative upload budget, tests candidates on unlabeled public inputs, and selects the update with the lowest measured loss.
- Retention of only public inputs on which the proxy and small language model agree.
- Upload of input indices and updated proxy weights so the cloud can reconstruct both proxy and teacher set.

## Procedure / Implementation Path
1. On each edge client, distill the local SLM into a lightweight proxy using dynamic subspace selection.
2. Use the second-order analysis to limit updates when curvature and privacy noise outweigh gradient-alignment gains.
3. Predict candidate loss changes within the cumulative upload budget and evaluate the leading candidates on unlabeled public inputs.
4. Apply the candidate with the lowest measured loss.
5. Keep only public inputs where proxy and SLM agree; upload their indices and the updated proxy weights.
6. In the cloud, reconstruct each proxy and teacher set and use both to train the target LLM.

## Results
- Across three tasks, two cloud models, and two privacy budgets, **DUPLEX-Half** improved mean cloud ROUGE-L by **5.03 points** over FedSVD, the strongest reported baseline.
- Total communication was reduced by **92.6%**.
- The abstract presents these as joint utility, privacy, and communication results; it does not provide a single scalar privacy guarantee independent of the evaluated budgets.

## Relevance to Our Domain
DUPLEX is relevant to edge-cloud federated learning where model updates are too costly or sensitive to share directly. The key design pattern is budget-aware, utility-guided selection of a compact proxy representation rather than indiscriminate upload of all parameters.

## References
- Paper: https://arxiv.org/abs/2612.41260
- Code: https://github.com/Kaslanae/DUPLEX
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.41260 (citationCount=0 at check time)
