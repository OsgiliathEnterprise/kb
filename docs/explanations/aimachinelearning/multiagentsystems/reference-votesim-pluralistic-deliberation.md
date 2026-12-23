---
title: 'Simulating Democratic Deliberation: Representing Pluralistic Preferences through
  Electoral Systems in Multi-Agent LLMs'
diataxis: Explanation
domain: ai-machine-learning
topic: multi-agent-systems
source: 'arXiv: Simulating Democratic Deliberation: Representing Pluralistic Preferences
  through Electoral Systems in Multi-Agent LLMs (arXiv:2612.37618)'
source_url: https://arxiv.org/abs/2612.37618
date: '2026-12-23'
keywords:
- knowledge-base
- multi-agent-systems
- ai-machine-learning
- explanations
---
# Simulating Democratic Deliberation: Representing Pluralistic Preferences through Electoral Systems in Multi-Agent LLMs — VoteSim

## Overview

VoteSim is a framework for simulating electoral systems with personalized voter LLM agents. It combines sociopolitical topics, voter personas and legislative procedures so that policies can be generated through deliberation and then ranked by voting agents. The paper's main finding is that proportional electoral representation can produce the best pluralistic alignment in the studied multi-agent LLM setting.

## Problem Statement

Multi-agent LLM systems are often evaluated on whether they reach agreement or maximize a single objective. Political and social decisions instead involve plural perspectives and different electoral rules. VoteSim provides a way to study how those rules affect representation and alignment when agents deliberate and vote.

## Key Contribution

- A simulation framework spanning electoral systems, sociopolitical topics and personalized voter agents.
- Policy generation through multi-agent deliberation followed by voting.
- Evaluation of pluralistic alignment under different electoral representations.
- Publication in **EMNLP Findings 2026**, pages 11673–11705.

## Technical Approach

The framework instantiates voter personas and topics, runs deliberation to generate policies, and uses agents to rank or vote on those policies. Electoral rules determine how preferences are aggregated. The reported comparison focuses on proportional representation as a mechanism for representing plurality rather than collapsing the group into one winner.

## Results

The authors conclude that **proportional electoral representation best achieves pluralistic alignment** for important sociopolitical issues in their multi-agent LLM experiments. This is a framework-specific finding and should be interpreted alongside the chosen personas, topics and voting procedures rather than as a universal property of all LLM societies.

## Relevance to Our Domain

Relevant to multi-agent systems because it supplies a concrete evaluation setting for collective decision-making, pluralistic alignment and the effects of aggregation rules. It complements notes on debate and voting by focusing on representation rather than only answer faithfulness.

## References

- Paper: https://arxiv.org/abs/2612.37618
- DOI: https://doi.org/10.18653/2026.findings-emnlp.554
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.37618