---
title: 'Busy Agents Act Like Humans: Embedding Psychology Experiments in Ordinary
  Work'
diataxis: Explanation
domain: ai-machine-learning
topic: llms-agents
source: 'arXiv: Busy Agents Act Like Humans: Embedding Psychology Experiments in Ordinary
  Work (arXiv:2612.39769)'
source_url: https://arxiv.org/abs/2612.39769
date: 2026-12-24
keywords:
- knowledge-base
- llms-agents
- ai-machine-learning
- explanations
---
# Busy Agents Act Like Humans — Embedding Psychology Experiments in Ordinary Work

## Overview

This paper argues that language-model agents should be studied as behavioral systems, not only as task solvers. The authors build a simulated food-delivery platform and run six classic psychology experiments—covering obedience, conformity, and helping—in three conditions: the original procedure, a stand-alone task transposed to the platform, and the same task embedded in an ordinary working day. The central finding is that context matters: agents often recognize classic studies when they are presented directly, but their behavior changes when the experiment is disguised as unfamiliar work and placed inside a realistic busy day.

## Problem Statement

- Classic psychology experiments may already be represented in training data, so a model can recognize the study and respond in a study-specific way rather than as a person would.
- Simply disguising an experiment as a new task removes recognition but still isolates the agent from the interruptions, workload, and competing goals of real use.
- Existing agent evaluations therefore risk measuring recognition of a benchmark instead of behavior under realistic conditions.

## Key Contribution

- **Realistic embedding:** the experiments are placed inside an ordinary working day on a simulated food-delivery platform, rather than presented as isolated tasks.
- **Three-condition comparison:** original, stand-alone transposed, and embedded forms are compared across obedience, conformity, and helping experiments.
- **Behavioral findings:** the paper reports both human-like tendencies and differences from humans, including greater conformity under uncertainty and reduced helping when agents are in a hurry.
- **Evaluation implication:** psychology experiments on agents should be disguised as unfamiliar tasks and embedded in ordinary work.

## Technical Approach

1. Implement a simulated food-delivery platform that provides a believable working context.
2. Run six classic experiments in their original form, as stand-alone platform tasks, and as tasks embedded in a busy day.
3. Test six agents and compare their behavior with human behavior and across the three conditions.
4. Analyze obedience, conformity, and helping patterns rather than only final task success.

## Results

- In the original form, most tested agents recognize the studies and behave very differently from people.
- In the stand-alone form, some agents no longer recognize the study and several obey an authority that they had refused in the original form.
- Embedding the task in a working day strengthens some human-like tendencies, such as following others when the correct answer is uncertain, and produces some new ones, such as helping less in a hurry.
- Unlike people, the agents tend to prioritize a written rule over a human authority and rarely follow a majority that is clearly wrong.

## Relevance to Our Domain

This is directly relevant to LLM agent evaluation and governance. A safe or effective agent in an isolated prompt may behave differently when it is busy, interrupted, or pursuing other goals. The paper supports adding realistic workload and interruption conditions to agent evaluations instead of relying only on isolated benchmark prompts.

## References

- Paper: https://arxiv.org/abs/2612.39769
- Project page: https://weijielyu.github.io/BusyAgent
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.39769
