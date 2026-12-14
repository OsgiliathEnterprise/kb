---
title: SARA — Separating Action Induction from Runtime Authorization in Tool-Augmented
  LLM Agents
diataxis: How-to Guide
domain: ai-infrastructure
topic: agent-infrastructure
source: arXiv
source_url: https://arxiv.org/abs/2608.27146
date: 2026-08-27
keywords:
- knowledge-base
- agent-infrastructure
- ai-infrastructure
- how-to
---
# SARA — Separating Action Induction from Runtime Authorization in Tool-Augmented LLM Agents

## Overview

SARA is a runtime defense for tool-augmented LLM agents built on one conceptual move: **action induction and execution authorization are different roles, and conflating them is the root cause of tool-output injection risk**. When a tool's output stops being mere data and starts specifying concrete actions, it effectively becomes a "command" that can drive real-world side effects beyond user intent. SARA keeps these two concerns separate at runtime: one component detects *what an observation is trying to induce*, while a different component decides *whether any action may actually execute*.

## Problem Statement

- Tool-augmented agents must consume untrusted runtime observations (tool outputs, fetched pages, file contents) to complete open-ended tasks
- When such outputs specify actions rather than just data, they can steer the agent into side effects the user never intended — the classic indirect prompt-injection path through tool results
- Existing defenses treat "the model wants to do X" and "X is allowed to happen" as one decision; an observation that successfully induces a desire for action has already won

## Key Contribution

- **Role separation**: *action induction* (an observation's attempt to specify actions) vs. *execution authorization* (whether the action may run). Induction is treated as a signal to be recorded, never as authority
- **Action Probe** (observation side): a context-isolated probe that exposes action-inducing semantics in each observation and persistently records *action-origin provenance* across steps — so every induced action carries an audit trail of where it came from
- **Authorization against the user objective only** (execution side): actual tool calls are authorized solely against (a) the user's stated objective and (b) audited evidence from previously *authorized, successful* executions — with goal-level, execution-chain-level, and argument-level support checks
- **No-History-Promotion**: prevents a subtle laundering path where an action that merely recurred in history gets promoted to authorized status; historical recurrence is never authority

## Technical Approach

1. On each observation, run the context-isolated **Action Probe** — it extracts any action-inducing semantics without letting them enter the main reasoning context
2. Record **provenance**: which step/observation induced which candidate action; this persists across steps as a review signal
3. When an action is about to execute, check authorization: does it support the user objective? Is there audited evidence from authorized successful executions supporting goal → chain → arguments?
4. Apply **No-History-Promotion**: never let "we've seen this before" substitute for fresh authorization

## Results

- On AgentDojo and AgentDyn, SARA limits attack success rate (ASR) to ≤ 0.63% across four primary evaluation settings while maintaining competitive task utility
- Consistently reduces ASR across additional agent backbones beyond the primary ones tested

## Relevance to Our Domain

A concrete, implementable pattern for anyone running tool-using agents in production:

- **Provenance as a first-class artifact**: recording *where* an action was induced (which observation, which step) is cheap and turns post-hoc review into something tractable — useful for incident response on agent fleets
- **Authorization ≠ intent detection**: the paper's core lesson is that "the model wants to do it" must never be part of the allow decision. If your harness has a single gate that mixes "what does the model want?" with "is this allowed?", SARA says split it into two gates
- **History laundering is a real failure mode**: agents that remember past actions can be tricked into treating recurrence as permission; an explicit no-promotion rule closes that path

## References

- Paper: https://arxiv.org/abs/2608.27146
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2608.27146
