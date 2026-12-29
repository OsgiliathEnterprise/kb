---
title: 'The Harness: One Agent Harness for Anything that Acts'
diataxis: How-to Guide
domain: ai-infrastructure
topic: agent-infrastructure
source: arXiv (2612.39739)
source_url: https://arxiv.org/abs/2612.39739
date: 2026-12-23
keywords:
- knowledge-base
- agent-infrastructure
- ai-infrastructure
- how-to
---
# The Harness: One Agent Harness for Anything that Acts

## Overview
The Harness is an open platform for agents that act from pixels. It replaces the usual choice between a narrow trained action model and a foundation model consulted for every action with a configurable decision pipeline: code first, then a learned policy, then a language model when needed.

## Problem Statement
Trained policies are fast and skilled but limited to their training distribution. A foundation model used directly for every action is general but can be slow, expensive, and unsafe. The paper also addresses the need for one harness to support different embodiments without rewriting the agent architecture.

## Key Contribution
- A common harness for robot control, desktop operation, and other pixel-based agents.
- Ordered decision stages: generated code, learned policy, and language model.
- Agent-written programs for perception, action, and result checking, with learned action models exposed as bounded skills.
- Agent-written guards at every step and a fixed shield that checks every command.
- Configuration-based integration of models, skills, tools, embodiments, and benchmarks.

## Technical Approach
The model writes programs rather than directly emitting every action. Those programs call learned skills, while guards react without querying the model and the fixed shield mediates commands. This separates general reasoning from fast, constrained execution.

## Procedure / Implementation Path
1. Define the skills, tools, and embodiment-specific action models available to the harness.
2. Let the model generate programs that perceive, act, and check their own results.
3. Keep guards and the fixed command shield in the execution path.
4. Evaluate on held-out tasks and compare against using the GUI policy alone.

## Results
- The Max setting reports **72.12 Score (64.58% success rate)** across all 34 non-Open RoboDojo tasks in four dimensions using compiled skill programs with SAM 3 perception and joint control.
- OSWorld success is **59.4%**, compared with **46.4%** for the GUI policy alone, a 13.0-percentage-point improvement.
- In Minecraft, starting with an empty inventory on an unseen seed and no game commands, the harness defeats the Ender Dragon in one run in **46 min 02 s with zero deaths**.
- The reflex tree responds in a **0.001 s median**, versus **2.25 s** for a median model reply.

## Relevance to Our Domain
This is directly relevant to agent infrastructure: it shows how general model reasoning can be bounded by compiled skills, guards, and a fixed execution shield. It is especially useful when agent latency and command safety must be considered together.

## References
- Paper: https://arxiv.org/abs/2612.39739
- Code: https://github.com/EvolvingLMMs-Lab/the-harness
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.39739?fields=title,citationCount,year (citationCount=3 at lookup)
