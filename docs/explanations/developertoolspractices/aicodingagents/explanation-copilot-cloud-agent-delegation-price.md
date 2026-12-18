---
title: '"Fix This, Please": The Price of Delegating Tasks to the GitHub Copilot Cloud
  Agent'
diataxis: Explanation
domain: developer-tools-practices
topic: ai-coding-agents
source: 'arXiv: "Fix This, Please": The Price of Delegating Tasks to the GitHub Copilot
  Cloud Agent (arXiv:2612.28460)'
source_url: https://arxiv.org/abs/2612.28460
date: 2026-12-18
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- explanations
---
# The Price of Delegating to the GitHub Copilot Cloud Agent (AgentLogs Study)

## Overview
Assigning a GitHub issue to the Copilot cloud agent and reviewing the resulting PR is a different interaction mode than chat: you state the task once, and when the PR misses the intent, your review comment becomes the next prompt — each round burning credits and review time. This study measures that loop end-to-end on **AgentLogs**, a dataset linking prompts, execution traces, token usage, and pull requests for **363,624 agent tasks across 40,565 public repositories** — the first to tie request type, cost, and follow-up outcome together for the same task.

## What Developers Actually Delegate (Intent Mix)
| Intent class | Share of tasks | PR merge rate |
|---|---|---|
| Code authoring | 49.4% | 78% |
| Failure reporting | 21.1% | — |
| Delegation-style requests | — | 79% |
| Inquiry (questions) | 4.6% | 57% |
| **Overall** | ~70% is authoring + failure reporting | **77%** |

Roughly one in four resolved PRs is rejected (compare: 46% merge for agent fixes on AIDev). Question-oriented prompts are rare and merge worst — the cloud agent is used as a *doer*, not an *asker*.

## Where the Cost Accumulates (Token Economics)
- Output-token cost is highest for **code authoring (17.4k tokens)** and lowest for **review (3.5k)**.
- **Follow-up rounds generate 57% of a steered task's total output tokens** — delegation never means one-shot. The dominant follow-up type is iterative modification (41.4%).
- **48%** of tasks trigger at least one additional corrective round after steering; yet most tasks converge and only **7%** end in developer takeover.

## How to Read These Numbers
- Concrete, code-shaped asks ("author X", "fix failing test Y") are the high-yield one-liners; open-ended questions routed through the issue-assign flow are low-yield.
- Budget for ~1.5–2× the initial run's tokens once you account for steering rounds; the marginal conversation, not the first PR, is the cost center.
- The 77% merge rate is an outcome ceiling only if review is the acceptance gate — relevant when combining with verification pipelines ([[explanation-verification-gap-agent-authored-security-prs]], [[reference-swe-bench-pro-v2-coding-benchmark]]).

## Relevance to Our Domain
Provides the empirical cost/outcome baseline missing from our coding-agent notes ([[explanation-agenttax-coding-agents-shared-systems-workload]], [[howto-timeout-cascades-coding-agent-cost]]): which tasks merit one-line delegation, which asks produce merged changes, and where credit spend concentrates. Useful for setting team policy on cloud-agent usage and for sizing review capacity.

## References
- Paper: https://arxiv.org/abs/2612.28460
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.28460
