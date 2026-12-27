---
title: 'RSI-Galaxy: Evolve, Scale and Internalize Harness for General Agents'
diataxis: How-to Guide
domain: ai-machine-learning
topic: self-improving-models
source: arXiv
source_url: https://arxiv.org/abs/2612.41368
date: 2026-12-24
keywords:
- knowledge-base
- self-improving-models
- ai-machine-learning
- how-to
---
# RSI-Galaxy — Evolve, Scale and Internalize Harness for General Agents

## Overview
RSI-Galaxy is a recursive self-improvement pipeline for agent harnesses. It evolves task-specific scaffolds in sandboxed environments, collects successful trajectories at scale, and distills those trajectories into one general agent through supervised fine-tuning. The central design choice is to keep runtime plumbing fixed while evolving the policies that control prompting, planning, tools, memory, and context compaction.

## Problem Statement
Long-horizon agents depend on more than model capability: a fixed harness can fail on tasks that require different planning, tool composition, state persistence, or compaction strategies. Static retries do not necessarily produce diverse or efficient supervision, and repeatedly rewriting the whole runtime can introduce infrastructure defects rather than improve task behavior.

## Key Contribution
- A plug-and-play Fixed Main Loop separates invariant execution mechanics from five evolvable modules: Prompt, Plan, Tool, Memory, and Compact.
- A bounded Generate → Analyze → Evolve loop uses sandbox rewards and clean-termination checks to select passing harnesses and traces.
- The Scale stage aggregates more than 1,000 open-source MCP services into a corpus of over 10,000 verifiable tasks and a diverse harness collection.
- The Internalize stage converts passing trajectories into supervised fine-tuning data for a single general agent.

## Technical Approach
The evolution loop admits and hashes each candidate harness, executes it in a fresh sandbox, and records its trace and terminal reward. A read-only analyst diagnoses call-indexed failures while an evolver makes module-scoped patches. A revision ceiling bounds the search. Passing traces are exported only after a clean full-score run; evaluation of internalized models uses each benchmark's native harness rather than the task-specific collection scaffold.

## Procedure
1. Pin the turn loop, tool dispatch, permissions, compaction triggers, and trace serialization in a shared runtime loop with lightweight adapters.
2. Start from a static baseline or a generated task-specific harness and run it in an isolated sandbox.
3. Inspect the execution trace and terminal reward, then patch only the modules implicated by the failure.
4. Repeat within the revision budget and retain a clean, full-score candidate and its passing trace.
5. Aggregate passing task–harness pairs across the MCP task corpus and use their trajectories for supervised fine-tuning.
6. Evaluate the resulting model under fixed native harnesses and held-out tasks to test transfer.

## Results
- On DeepSeek-V4.1-Flash-1017 with ReAct, plug-and-play evolution improved AutomationBench by 6.33 percentage points, MCPMark Verified by 5.51 points, and SkillsBench by 4.79 points; Codex showed an average gain of 4.48 points.
- Training-pool full-score coverage rose from 52.4% at the initial harness to 79.5% after bounded evolution, compared with 47.8% for static pass@4. On tasks failed by all four static attempts, evolved coverage reached 65.4%.
- For matched successful tasks, median assistant turns fell from 40 to 24 and median SFT trajectory length fell from 155.9k to 126.6k tokens.
- After internalization into Qwen3.6-27B, MCPMark Verified reached 79.53 versus 73.23 for Static Pass@4, AutomationBench reached 52.33 versus 47.17, and SkillsBench reached 62.92 versus 49.26.

## Relevance to Our Domain
This note fits Self-Improving Models and agent infrastructure because it treats the harness as a persistent, evolvable artifact and tests whether harness-guided behavior transfers into model weights. Practical adoption should preserve sandboxing, clean-termination checks, and held-out evaluation.

## References
- Paper: https://arxiv.org/abs/2612.41368
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.41368?fields=title,citationCount,year
- Related KB paper, RSIBench: https://arxiv.org/abs/2612.41450
- Related infrastructure paper, RSI-Scale: https://arxiv.org/abs/2612.40527
