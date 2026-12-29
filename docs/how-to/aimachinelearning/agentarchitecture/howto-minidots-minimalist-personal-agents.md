---
title: 'MiniDots: A Minimalist Harness for Proactive and Personal Agents'
diataxis: How-to Guide
domain: ai-machine-learning
topic: agent-architecture
source: 'arXiv: MiniDots: A Minimalist Harness for Proactive and Personal Agents (arXiv:2612.42491)'
source_url: https://arxiv.org/abs/2612.42491
date: 2026-12-26
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- how-to
---
# MiniDots: A Minimalist Harness for Proactive and Personal Agents

## Overview
MiniDots is a compact personal-agent harness organized around a central orchestrator and four lightweight specialists: Memory, Invoke, Skill, and Working. They share a unified personal workspace, while the execution loop is summarized as ground, execute, verify, and retain. The design targets proactive assistance across changing multi-session workflows rather than treating memory as an isolated storage component.

## Problem Statement
Personal assistants must account for preferences and needs that evolve between sessions, including requirements that were not stated explicitly. Existing harnesses can become modular and complex while still separating the storage of user knowledge from the decision about when that knowledge applies. Proactivity also tends to depend on external triggers instead of being part of normal execution.

## Key Contribution
- Uses one orchestrator and four specialists instead of a large collection of modules.
- Places persistent user knowledge, reusable skills, and proactive consultation in the live execution path.
- Connects these functions through a ground-execute-verify-retain loop over a common workspace.
- Reports both task performance and efficiency, positioning the harness on a performance-efficiency Pareto frontier.

## Technical Approach and Procedure
1. Maintain a shared personal workspace containing the information needed by the agent.
2. Let the central orchestrator coordinate Memory, Invoke, Skill, and Working.
3. Ground the current request in persistent knowledge and reusable skills, execute the resulting actions, verify the outcome, and retain useful state.
4. Include proactive consultation when requirements are implicit, rather than waiting only for an explicit external trigger.
5. Compare the harness with same-backbone baselines on proactive personal-assistance benchmarks and inspect its efficiency trade-offs.

## Results
With GLM-5.2, the authors report improvements over the strongest same-backbone baselines of 11.0 points on AgentIF-OneDay's Latent Instruction Inference, 5.8 and 5.3 points on π-Bench proactivity and completeness, and 5.4 points on VitaBench 2.0. The paper also compares the resulting harness with Hermes, OpenClaw, and OneDayAgent. Source code is linked from the arXiv abstract.

## Relevance to Our Domain
MiniDots provides a concrete example of how a small agent harness can integrate memory applicability, skills, and proactivity. It is useful for comparing personal-agent architectures by both benchmark quality and operational efficiency, rather than by module count alone.

## References
- Paper: https://arxiv.org/abs/2612.42491
- Code linked by the paper: https://github.com/123xfz/minidots
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.42491

## Grounding
Checked on 2026-12-29 against the arXiv abstract page and API record. The note is an original synthesis; citation-impact and related-work lookups were unavailable during this run.
