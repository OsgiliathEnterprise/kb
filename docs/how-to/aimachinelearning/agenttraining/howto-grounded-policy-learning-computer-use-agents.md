---
title: Grounded Policy Learning for Computer Use Agents
diataxis: How-to Guide
domain: ai-machine-learning
topic: agent-training
source: 'arXiv: Grounded Policy Learning for Computer Use Agents (arXiv:2612.04357)'
source_url: https://arxiv.org/abs/2612.04357
date: 2026-12-03
keywords:
- knowledge-base
- agent-training
- ai-machine-learning
- how-to
---
# Grounded Policy Learning for Computer Use Agents

## Overview
Computer use agents (CUAs) built on multimodal LLMs perceive screenshots and drive real desktop applications over long horizons — but they routinely take actions that are plausible for the task yet **not grounded in the screen actually shown**. This note walks through Grounded Policy Learning (GPL), a reinforcement-learning recipe that fixes this by rewarding screen-grounded actions, plus CUASense, a new benchmark whose screen-sensitivity index measures how much an agent's behavior actually depends on the current screenshot.

## Problem Statement
Why do CUAs act without looking? The paper traces the failure to imitation learning on human demonstrations: in those demos, nearly every action has its intended effect, so the model can predict "the next plausible action" from the instruction and its own action history **without reading the current screen**. The policy learns a task script, not a perception-to-action mapping.

## Key Contribution
- A diagnosis of ungrounded CUA behavior as an artifact of demonstration data, not just model capacity.
- **GPL**: a simple RL framework that rewards actions matching the *current screen* rather than actions merely plausible for the task.
- **Counterfactual state pairs** to make the reward honest: the agent cannot earn the grounding reward by ignoring the screen.
- **CUASense**, a benchmark with a *screen sensitivity index*: how much an agent's actions change when only the current screenshot is edited.

## How-To: Training a Grounded CUA

1. **Start from a standard CUA** (e.g., Qwen3.5-9B or UI-Venus-2-9B) trained on human demonstrations — expect plausible-but-ungrounded actions as the baseline failure mode.
2. **Construct counterfactual state pairs.** For each training state, keep the instruction and previous actions identical and create a realistic variant by one of two edits:
   - replace **one sentence** of the agent's self-written screen description with a sentence describing the *previous* or *next* screen; or
   - swap **one interface element** in the screenshot for a similar element taken from another screenshot.
3. **Train with RL on the pairs.** The reward credits actions that match the current screen; because the variant states look identical from the instruction/history side, the only way to keep earning reward is to actually read the screen.
4. **Measure grounding, not just success.** Track CUASense's screen sensitivity index alongside task success — an agent can improve on benchmarks while still being ungrounded.

## Results
With only **1K AgentNet demonstrations** of RL:

- OSWorld-Verified success rate: **37.6% → 48.0%** on Qwen3.5-9B and **63.6% → 68.3%** on UI-Venus-2-9B.
- Screen sensitivity index (Qwen3.5-9B): **54.7 → 63.0**.

Context: OSWorld-Verified is the repaired, execution-evaluated real-computer benchmark (July 2025 release); as of late 2026 the best verified agents sit around 90%, so small models still have large headroom and grounding is one of the cheapest levers available to them.

## Relevance to Our Domain
For anyone building or fine-tuning computer-use / GUI agents: this gives a concrete, low-data recipe (counterfactual pairs + screen-matching reward) for the classic "agent acts from its script instead of the screen" failure, and a metric (screen sensitivity index) to verify the fix. Pairs well with the KB's agent-evaluation notes on benchmark validity — success rate alone can mask ungrounded behavior.

## References
- Paper: https://arxiv.org/abs/2612.04357
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.04357
