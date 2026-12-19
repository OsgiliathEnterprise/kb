---
title: 'The second half of harness design: from agents to Bots'
diataxis: Explanation
domain: ai-machine-learning
topic: agent-architecture
source: 'arXiv: The second half of harness design: from agents to Bots (arXiv:2611.41723)'
source_url: https://arxiv.org/abs/2611.41723
date: 2026-12-01
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- explanations
---
# The second half of harness design: from agents to Bots

## Overview
This is a **Perspective** paper arguing that the "second half of harness design" is the move from **agents** — AI organized around discrete tasks, driven by a human conversation with a task in hand — to **Bots**: persistent AI individuals that keep taking part in work *across* tasks. Bots actively accumulate and correct past experience, adjust goals within their authorization, and build long-term collaborative relationships with people and other Bots. The paper proposes operational criteria for telling the two apart and sketches the research-infrastructure consequences.

## Problem Statement
Current agent harnesses are task-scoped: a human starts a conversation with a goal, the agent works toward it, and the interaction ends. The authors argue this leaves an entire design space unexplored — persistent AI participants that are driven not by a single user request but by **a stream of pushed messages that carry no purpose of their own**, and that must judge for themselves *whether* to act and *what* to do. Understanding what such "Bots" require, and how they differ from agents, is the framing problem this piece addresses.

## Key Contribution
- **A conceptual distinction** between task-driven agents and cross-task Bots, with the driving signal (one-off conversation vs. purpose-less message stream) as the key differentiator.
- **Four operational conditions** for identifying a Bot, plus **consciousness as a fifth condition** reserved for a *mature* Bot.
- An analysis of the **downstream effects** on research demand, collaborative networks, and research infrastructure — including how AI may move from carrying out set research plans to shaping how scientific questions form, how collaboration is organized, and how research resources are allocated.
- The governance questions that follow: **responsibility, risk, and evaluation** of persistent AI participants.
- **Three predictions testable by 2029**, and a sketch of one possible path toward the formation of an "AI society."

## Why It Matters (and How to Read It)
This is explicitly a position/perspective piece rather than an empirical study — its value is as a vocabulary and a set of testable predictions, not as measured results. It is most useful as:
- A **taxonomy** for the agent → Bot transition (the four + one conditions give concrete checkpoints to evaluate a system against).
- A **research agenda**: which infrastructure, evaluation, and responsibility questions become urgent once AI participants are persistent rather than task-bound.
- A companion to the KB's existing harness-design notes by extending them past the single-task horizon they mostly assume.

## Relevance to Our Domain
The KB has deep coverage of agent *harnesses* (the runtime scaffolding around a model). This paper pushes that discussion forward: if the unit of work stops being "one task in one conversation" and becomes "a persistent participant in an ongoing stream," then harness design must account for cross-task memory, self-directed goal adjustment within authorization bounds, and multi-Bot collaboration. The four operational conditions are a practical rubric for classifying existing agent systems on that spectrum.

## References
- Paper: https://arxiv.org/abs/2611.41723
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.41723
