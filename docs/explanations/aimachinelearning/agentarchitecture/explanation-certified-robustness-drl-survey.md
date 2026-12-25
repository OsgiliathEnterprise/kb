---
title: Certified Robustness for Deep Reinforcement Learning — Survey Taxonomy
diataxis: Explanation
domain: ai-machine-learning
topic: agent-architecture
source: 'arXiv: Certified Robustness for Deep Reinforcement Learning: A Survey (arXiv:2612.40271)'
source_url: https://arxiv.org/abs/2612.40271
date: '2026-12-25'
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- explanations
---
# Certified Robustness for Deep Reinforcement Learning — Survey Taxonomy

**Authors:** Zhongrui Zhao, Yanan Cai, Zhigang Lu, and collaborators  
**Subjects:** cs.LG, cs.CR  
**Publication note:** accepted by ACM Computing Surveys

## Overview

This survey is dedicated to **certified robustness** in deep reinforcement learning. It distinguishes a guarantee that holds for every perturbation inside a predefined bound from empirical robustness, which only shows that particular evaluated attacks failed. The paper proposes taxonomies for both the certification mechanisms and the certification criteria used to make those guarantees.

## Problem Statement

Existing surveys of robust DRL generally mention certification only briefly or conflate it with empirical robustness. That makes it difficult to compare methods, understand what is actually guaranteed, and choose an appropriate certification criterion for a given agent.

## Key Contribution

- A systematic taxonomy of certified-robustness strategies organized by their **certification mechanisms**, with analysis of strengths, limitations, and applicability.
- A systematic taxonomy of **certification criteria** organized by strictness and target, with attention to trade-offs.
- Five major challenges and five corresponding future research directions.

## Technical Approach

The paper is a conceptual survey rather than a new benchmark. Its central distinction is between:

- **Certified robustness:** a theoretical guarantee over all admissible perturbations within a specified bound.
- **Empirical robustness:** evidence from a finite set of tested attacks, without a guarantee for untested perturbations.

The full paper contains the detailed mechanism and criterion taxonomies; this note should be used as an entry point rather than a substitute for those tables.

## Results

- No new empirical benchmark is reported.
- The contribution is the dedicated taxonomy and analysis of certified robustness in DRL, and the paper was accepted by ACM Computing Surveys.

## Relevance to Our Domain

For agent architecture and safety, this survey provides a vocabulary for evaluating robustness claims. In particular, it helps separate “worked on the tested attacks” from “guaranteed for the whole perturbation set,” which is important when agents operate in security-sensitive environments.

## References

- Paper: https://arxiv.org/abs/2612.40271
- PDF: https://arxiv.org/pdf/2612.40271
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.40271
