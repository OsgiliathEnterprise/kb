---
title: Break It Down, Pass It On — Cross-Task Skill Transfer in LLM Agents
diataxis: Explanation
domain: ai-machine-learning
topic: llms-agents
source: arXiv
source_url: https://arxiv.org/abs/2608.20274
date: 2026-08-20
keywords:
- knowledge-base
- llms-agents
- ai-machine-learning
- explanations
---
# Break It Down, Pass It On — Cross-Task Skill Transfer in LLM Agents

## Overview

LLM agents can induce skills from completed tasks and reuse them later, growing more capable with experience. But induced skills often transfer unreliably — and can even *harm* the agent that retrieves them. This paper runs a comprehensive, controlled study of how the *way* skills are induced shapes their transfer across tasks, along the two axes on which existing methods differ: task-level vs. subtask-level skill induction, and text vs. code skill formats. It then explains the results through two measurable properties of skills — specificity and abstractness — and proposes a combined "skill utility score" that predicts transfer success without executing any task.

## Problem Statement

- Agent-induced skills transfer unreliably across tasks and can hurt the retrieving agent
- It was an open question when (and why) induced skills transfer
- Practitioners lacked a cheap way to judge whether a skill in memory is useful before spending compute on a new task

## Key Contribution

- **Controlled 2×2 study** over task-level vs. subtask-level induction and text vs. code skill format
- **Core empirical finding**: task-level skills mostly push the agent *below* its no-memory baseline, whereas subtask-level skills lift it *above* baseline on average; text skills transfer better than code skills
- **Mechanistic explanation via two properties**: *specificity* (how closely a skill matches real tasks) and *abstractness* (how evenly its relevance spreads across tasks). Neither alone predicts task success, but their **combined effect does**
- **Skill utility score**: a single metric computed from the skill and task descriptions *alone* (no task execution) that correlates consistently with downstream task success — a practical pre-flight diagnostic for a skill memory

## Technical Approach

1. Induce skills from completed tasks along both axes (task-level/subtask-level × text/code)
2. Transfer each induced skill to new tasks and measure against the no-memory baseline
3. Quantify each skill's specificity and abstractness from the skill text and task descriptions
4. Show the joint (specificity, abstractness) effect predicts transfer success where each alone does not
5. Define the skill utility score from skill + task descriptions only, and validate it against realized task success

## Results

- Task-level skills mostly degrade performance below the no-memory baseline; subtask-level skills raise it above baseline
- Text skills transfer more reliably than code skills
- The combined specificity+abstractness signal predicts transfer success; subtask-level and text skills score higher on the utility score
- The utility score correlates with task success using only skill and task descriptions — no execution required

## Relevance to Our Domain

This is directly relevant to the skill-memory work already in the KB (e.g., GSE — globally reusable skills for coding agents):

- **Granularity matters**: prefer *subtask-level* skill induction over whole-task skills if the goal is cross-task transfer — whole-task skills tend to be too specific and drag performance down
- **Prefer text over code skills** for portability across tasks in the memory
- **Utility score as a gate**: the skill utility score is a cheap, execution-free way to prune a skill memory before a new task runs — a practical design input for any agent that maintains a skill library
- **The specificity/abstractness frame** gives a principled vocabulary for why some skills generalize and others don't, which helps when diagnosing a weak skill memory

## References

- Paper: https://arxiv.org/abs/2608.20274
- PDF: https://arxiv.org/pdf/2608.20274
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2608.20274
