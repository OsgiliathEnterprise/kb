---
title: 'Predict the Product, Not the Observation: Product-Level World Models for Coding
  Agents'
diataxis: Explanation
domain: developer-tools-practices
topic: ai-coding-agents
source: 'arXiv: Predict the Product, Not the Observation: Product-Level World Models
  for Coding (arXiv:2612.04946)'
source_url: https://arxiv.org/abs/2612.04946
date: 2026-12-04
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- explanations
---
# Predict the Product, Not the Observation: Product-Level World Models for Coding Agents

## Overview

World models help LLM agents plan and learn by predicting how an environment changes in response to actions. Existing agent world models mostly predict the **next observation** — but for coding agents, observations are a poor proxy for what actually matters: an edit returns the same confirmation whether or not it fixes a bug, and local tests can disagree with official outcomes. This paper argues that world models for coding agents should instead forecast the **state of the product** the agent is building — whether the code passes official tests and how the rendered program behaves — and introduces **PreVision**, a training approach that internalizes that product-level forecasting to guide action selection.

## Problem Statement

For coding tasks, *observation-level* prediction fails: the environment's feedback (a tool confirmation, a local test result) often does not reflect meaningful changes in program behavior. An agent that learns to predict "the next observation" is learning to predict noise — confirmations that look identical whether the bug is fixed or not. The gap between what the agent observes and what the product actually does is exactly where coding-agent planning breaks down.

## Key Contribution

- A conceptual reframing: world models for coding agents should **forecast the product**, not the next observation (does it pass official tests? how does the rendered program behave?).
- **PreVision** — a training approach that internalizes product-level world modeling by writing **verified product forecasts into the agent's reasoning at key decision points during training**, teaching the agent to anticipate outcomes and act on its own predictions.
- **ProWM-Bench** — a benchmark that evaluates agent ability and world-model ability on the *same* real repository tasks, so the two can be compared directly.

## Technical Approach

During training, PreVision injects verified forecasts of product state (test pass/fail, rendered behavior) into the agent's reasoning trace at decision points. The agent thereby learns to *anticipate* the outcome of an edit before committing it and to select actions based on its own internal predictions rather than on uninformative observations. This converts world-model capability into better action selection without changing the serving-time architecture.

## Results

On ProWM-Bench, PreVision improves **trial-level task success** over agent-only training by:

- **+10.4 percentage points** on SWE-MM
- **+7.7 points** on SWE-rebench V2 + ScaleSWE

while also improving the product-level prediction itself — evidence that learning to forecast product outcomes within reasoning translates into better task completion.

## Relevance to Our Domain

A clean conceptual addition to the KB's coding-agent coverage: it identifies *why* observation-prediction world models underperform for code (observations ≠ product state) and gives a concrete training-time mechanism (verified forecasts in-reasoning) to close that gap. Pairs naturally with existing notes on agent planning, SWE-bench-style evaluation, and harness design — the "predict the artifact, not the tool output" principle is a reusable diagnostic for any agent whose environment feedback is weakly coupled to real progress.

## References

- Paper: https://arxiv.org/abs/2612.04946
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.04946
- Code: https://github.com/SIMONLQY/PreVision · Dataset: https://huggingface.co/datasets/simonlqy/ProWM-Bench
