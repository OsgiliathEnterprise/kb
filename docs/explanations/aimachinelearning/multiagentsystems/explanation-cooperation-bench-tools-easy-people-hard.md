---
title: 'Cooperation Bench: Tools Are Easy, People Are Hard'
diataxis: Explanation
domain: ai-machine-learning
topic: multi-agent-systems
source: 'arXiv: Cooperation Bench: Tools Are Easy, People Are Hard (arXiv:2612.15271)'
source_url: https://arxiv.org/abs/2612.15271
date: 2026-12-10
keywords:
- knowledge-base
- multi-agent-systems
- ai-machine-learning
- explanations
---
# Cooperation Bench: Tools Are Easy, People Are Hard

## Overview
Scale AI and collaborators (Dumitru, Trinh, Arakelyan et al., 29 authors, arXiv:2612.15271, submitted 2026-12-09, 45 pp.) introduce **Cooperation Bench**, a benchmark that grades LLM agents on the *social* half of office work — asking, waiting, and informing — rather than on tool-calling correctness. Even an agent that gets every tool call right can fail the job when the job depends on live colleagues.

## Problem
Enterprise agents are starting to handle real office workflows (reading mail, updating records, drafting documents), but existing benchmarks mostly grade tool handling. Real work is done *with people*: you must ask the colleague who knows something, wait for the one who decides, and tell those who are affected. Existing evaluations do not test these three behaviors under realistic time pressure.

## Key Contribution
- A benchmark of **75 tasks (25 public, 50 private)** set in a simulated property-management company with 11 office services and **287 tools**; the scenario is an absent employee leaving one request behind, and the agent takes over their accounts.
- **Live human-in-the-loop dynamics**: simulated colleagues take minutes to reply and hold information the agent can only obtain by asking; the clock runs at real speed and new messages arrive while the agent works.
- Tasks are long-horizon: **median 217 tool calls**, up to 2,449 in passing runs, 5,557 in the longest run overall.
- Evaluation of **22 models from 12 providers**, three runs per task. The best model reliably solves only **38.7%** of tasks.

## Findings: the three failure modes
Models fail in three characteristic ways — **they do not ask, they do not wait, they do not tell**. In 69 of the 75 tasks, *not asking* is the most common failure. The two leading models score almost identically but fail differently: Claude Fable 5.2 mostly fails to ask, while GPT-6.2 Astra mostly fails to tell affected parties.

## Technical Approach
Each task is graded on the three cooperation behaviors separately, so a run that finishes the paperwork without consulting or notifying anyone is scored as a failure. The environment is event-driven at wall-clock speed, which punishes both impatient agents (acting before a decision arrives) and passive ones (never initiating the question loop).

## Relevance to Our Domain
This is the strongest current evidence that agent capability gaps have moved from tool use to **organizational coordination**. For anyone deploying agents into enterprise workflows, the eval checklist must include: does the agent ask when information is held by a person, does it respect async decision latency, and does it proactively notify stakeholders. The public 25-task split is released on Hugging Face (`ScaleAI/cooperation-bench` — public split 25 task rows + 1.65k run rows, verified live 2026-12-10), making it practical to run internally.

## References
- Paper: https://arxiv.org/abs/2612.15271
- Dataset: https://huggingface.co/datasets/ScaleAI/cooperation-bench
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.15271
