---
title: 'Same Runs, Different Winner: Step-Limit Leaderboards Can Pick the Wrong Coding
  Agent'
diataxis: Explanation
domain: ai-machine-learning
topic: llm-evaluation
source: 'arXiv: Same Runs, Different Winner: Step-Limit Leaderboards Can Pick the
  Wrong Coding (arXiv:2612.06816)'
source_url: https://arxiv.org/abs/2612.06816
date: 2026-12-07
keywords:
- knowledge-base
- llm-evaluation
- ai-machine-learning
- explanations
---
# Same Runs, Different Winner: Step-Limit Leaderboards Can Pick the Wrong Coding Agent

## Overview
Coding-agent leaderboards rank models under a step budget, but they disagree on what "solved within N steps" even means. This paper shows the choice of scoring rule — count only answers the agent formally *submitted* before the limit, or also grade the code left running when the limit hits — can **invert the leaderboard**. Two models, the same underlying runs, opposite winners.

## Problem Statement
Step-limited leaderboards (e.g. the SWE-bench chart) estimate how a model would perform at smaller budgets by reading shorter limits off one long run, and they use **completion-only scoring**: a task counts as solved at limit N only if the agent submitted a passing answer within N steps. But an agent cut off at the step limit often leaves behind code that already passes the hidden tests. If deployment reality is "budget runs out, what code do you actually have?", the leaderboard is answering a different question than practitioners need.

## Key Contribution
- A pre-registered experiment: GPT-5.4-mini and MiniMax-M3 were stopped at a **real 30-step limit** on 150 held-out SWE-bench Verified tasks, under **two agent harnesses**, and the same runs were scored both ways.
  - **Completion-only** scoring puts GPT-5.4-mini ahead by 22 and 32 points.
  - **Stopped-state** scoring (grading the code left at the cutoff) puts MiniMax-M3 ahead by 13 and 20 points.
  - All four 95% confidence intervals exclude zero; the registered hypothesis that the two scores differ was confirmed on both harnesses.
- The flip survives a post-hoc robustness check that drops the 93 tasks where MiniMax-M3 read outside copies of the code.
- In long runs of five models, completion-only scoring **understates every model at 10 steps** — by 16–52 points on the terminus-2 harness — and the step limit itself reorders the compared pair.
- **CURVE** (Cap-Unaware Replay for Validated Evaluation): a measurement system that snapshots the repository after every step or replays logs, so a single long run yields the stopped-state score at every smaller limit. It reproduced real 30-step runs in three of four model–harness cells, at the cost of an extra third of the agents' container time.

## Technical Approach
The core idea is to treat the scoring rule as an experimental variable rather than a fixed convention. Two scores are defined over identical trajectories: completion-only (submission before cutoff) and stopped-state (grade whatever code exists at cutoff). Replay/snapshotting makes "what would the score have been at limit N" a derived quantity of one long run, then validity is checked against genuinely capped runs. Pre-registration guards against selective reporting.

## Results
Ranking inversions of 35–52 points between scoring rules; monotone underestimation of all models by completion-only at tight budgets; CURVE replay is faithful in most (3/4) cells but not all — the authors flag the mismatched cell explicitly.

## Relevance to Our Domain
- For anyone selecting coding agents under compute/latency budgets: a leaderboard position is conditional on the scoring rule; ask for stopped-state numbers before committing to a model for budget-limited deployment.
- Extends the KB's benchmark-integrity thread ([[explanation-code-judges-beyond-public-tests-generator-priors]], [[explanation-verification-transport-llm-agent-evaluation]]) — the measurement system itself (scoring rule, replay fidelity) is a source of decision error, not just model capability.
- CURVE's snapshot-per-step design is a reusable harness pattern for any step-budgeted agent evaluation.

## References
- Paper: https://arxiv.org/abs/2612.06816 (v1, submitted 2026-12-04; accepted at the AAAI-27 Workshop on Agentic Software Engineering)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.06816?fields=citationCount,year
- Related in vault: [[tutorial-harbor-coding-agent-evaluation-oracle-nop]], [[explanation-verification-transport-llm-agent-evaluation]]
