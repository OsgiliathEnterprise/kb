---
title: 'EditRL: Adapting Coding Agents to Proprietary Code with Static Analysis and
  Execution Feedback'
diataxis: How-to Guide
domain: software-development
topic: ai-assisted-development
source: 'arXiv: EditRL: Adapting Coding Agents to Proprietary Code with Static Analysis
  and Execution Feedback (arXiv:2612.39703)'
source_url: https://arxiv.org/abs/2612.39703
date: 2026-12-24
keywords:
- knowledge-base
- ai-assisted-development
- software-development
- how-to
---
# EditRL — Adapt Coding Agents with Static and Execution Feedback

## Overview

EditRL adapts coding agents to proprietary codebases through agentic reinforcement learning on tasks mined from real developer-agent sessions. Its reward combines a static check—the codebase's type checker—with a dynamic check—a synthesized test verified to fail before the reference edit and pass afterward. The paper shows that the two signals catch different kinds of incorrect edits and are most effective when used together.

## Problem Statement

- Public coding benchmarks often provide tests, but proprietary codebases frequently do not.
- Even when tests exist, they miss invalid API calls on paths that are never executed.
- A reward based only on static analysis can accept edits that are well-typed but behaviorally wrong; a reward based only on execution can accept edits that work on tested paths but break elsewhere.

## Procedure

1. **Mine tasks** from real developer-agent editing sessions in a proprietary codebase.
2. **Synthesize a test** for each task.
3. **Verify the test's validity:** it must fail before the reference edit and pass afterward.
4. **Train with agentic RL** using a reward that requires both checks to pass:
   - static: the codebase's type checker accepts the edit;
   - dynamic: the synthesized test passes after execution.
5. **Evaluate on held-out editing tasks** and compare against the starting model and a baseline coding agent.

## Key Contribution

- Task mining from real developer-agent sessions rather than only public benchmarks.
- A synthesized-test pipeline that validates the test before using it as a reward signal.
- A combined static-plus-dynamic reward designed to cover unexecuted paths and intended behavior.

## Results

- On held-out tasks from a large industrial monorepo, the share of edits passing both checks rises from **71.7% to 85.4%**.
- This is **8.9 points above Muse Spark 1.3**, while using fewer tokens.
- Gains over the starting model grow with edit size, reaching **17.4 points on the largest edits**.
- Ablations show that each signal alone mainly improves the check it rewards; combining them yields roughly **twice the pass@1 gain of static feedback alone** and **four times that of execution feedback alone**.

## Relevance to Our Domain

This is directly relevant to AI-assisted software development. It offers a concrete pattern for training coding agents on private repositories where tests are incomplete: mine real editing tasks, synthesize and validate tests, and combine type-checker feedback with execution feedback.

## References

- Paper: https://arxiv.org/abs/2612.39703
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.39703
