---
title: 'MEM-GEPA: Experience-Driven Evolution of LLM-Based Agents through Mutation
  Memory'
diataxis: How-to Guide
domain: ai-machine-learning
topic: agent-architecture
source: arXiv (2612.40020)
source_url: https://arxiv.org/abs/2612.40020
date: '2026-12-23'
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- how-to
---
# MEM-GEPA: Experience-Driven Evolution of LLM-Based Agents through Mutation Memory

## Overview
MEM-GEPA extends evolutionary optimization of LLM agents by storing structured mutation experiences in a parent–child memory graph. When a later reflection needs guidance, it can retrieve previous mutations and their outcomes instead of generating every reflection from scratch.

## Problem Statement
Standard GEPA evolves an agent through genetic-style mutations and reflective feedback, but useful experience is often discarded after each generation. Repeatedly re-deriving similar feedback increases latency and loses the lineage that would explain why one mutation succeeded or failed.

## Key Contribution
- Mutation feedback is stored as structured parent–child experiences rather than only as transient text.
- Later reflection retrieves relevant prior mutations from the memory graph.
- The agent can evolve from accumulated experience, making the optimization process more coherent across generations.

## Procedure
1. Initialize an LLM-based agent and define the mutation and reflection loop used by GEPA.
2. After a mutation and evaluation, store the experience as a structured node linked to its parent.
3. During later reflection, retrieve relevant prior mutation experiences from the graph.
4. Use those experiences, together with current feedback, to generate the next reflection and mutation.
5. Repeat across generations and compare the resulting validation performance with ordinary GEPA under matched runs.

## Results
- In the reported NeMo Gym interactive experiment, MEM-GEPA obtains a mean validation score of 86.67%, compared with 82.78% for GEPA, at their respective best-performing rollout checkpoints across three independent runs.
- The reported benefit concerns agent optimization quality; it is not a general guarantee for every agent task or backbone model.

## Verification and scope

The arXiv record lists **Amin Nikanjam, Ching-Ting Tsai, Bradley Rose, and Soroosh Shahtalebi**, submitted on 23 December 2026, and says the evaluation covers four benchmarks plus an interactive multi-step tool-using agent in NVIDIA NeMo Gym. It was accepted by ICSE's AGENT-2027. The 86.67% versus 82.78% interactive result is at the best-performing rollout checkpoints across three independent runs, not a guaranteed improvement for every task or model.

## Relevance to Our Domain
This is relevant to agent architecture and self-improving agent systems. The reusable pattern is to persist mutation lineage and retrieve it during later reflection, rather than treating each evolutionary step as isolated.

## References
- Paper: https://arxiv.org/abs/2612.40020
- DOI: https://doi.org/10.48550/arXiv.2612.40020
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.40020?fields=title,citationCount,year (citation check unavailable during this run)
