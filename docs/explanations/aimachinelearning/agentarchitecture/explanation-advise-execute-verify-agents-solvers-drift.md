---
title: Advise, Execute, Verify — Industrial Agents Paired with Exact Solvers Under
  Drift
diataxis: Explanation
domain: ai-machine-learning
topic: agent-architecture
source: 'arXiv: Advise, Execute, Verify: Pairing Industrial Agents with Exact Solvers
  Under Drift (arXiv:2612.23805)'
source_url: https://arxiv.org/abs/2612.23805
date: 2026-12-16
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- explanations
---
# Advise, Execute, Verify — Industrial Agents Paired with Exact Solvers Under Drift

## Overview
This paper studies the right division of labor between an LLM agent and a deterministic optimization solver for long-horizon industrial tasks, where — unlike coding — there is no cheap ground truth and enterprise records silently drift out of sync with physical reality. In a simulated aerospace certification plant (lapsed approvals, drifting labs, shared test articles), the key finding is that *who holds execution authority* matters far more than *whether a solver is available*: giving the solver to the agent as an advisory tool does nothing, while inverting control so the agent states beliefs and the solver executes yields large, consistent gains.

## Problem Statement
Software-engineering agents enjoy free retries and code-as-ground-truth. Industrial agents (scheduling, certification, sourcing) operate over long horizons against records that may be stale or wrong at any moment. Naively bolting an exact solver onto an LLM agent as just another tool leaves reliability unchanged — the paper asks what control split actually produces reliable behavior.

## Key Contribution
- **Advisory tool use fails**: offering the solver as a tool while the agent keeps execution authority gives **no gain** over the unassisted model.
- **Control inversion works**: the agent declares what it believes the records say, then *hands execution to the solver*. Mean performance rises **16.0 points (58.5 → 74.5/100)**; 3-run reliability quintuples (all three runs ≥70 on 10/24 episodes vs 2); consistent across two open-weight model families (+17.2, +5.2).
- **What actually drives the gain**: counterfactual replays decompose it — disciplined **pre-reuse testing** of shared resources contributes +29.6 points, while exact scheduling itself contributes only +11.8. Verification discipline beats optimizer cleverness.
- **Fact-checking gate**: validating the agent's stated facts against live tables before execution — *flagging mismatches without giving answers* — makes solver usage universal (+12.6 over paired unassisted runs).
- **Interruptibility under drift**: when records change mid-horizon after hand-off, only **interruptible execution** (solver halts and returns control when records drift) clearly beats the baseline (+29.0 on disrupted cases).
- Replicated directionally in a second automotive sourcing pilot.

## Technical Approach
The architecture is a three-phase protocol — **Advise** (LLM interprets messy records, states beliefs), **Execute** (exact solver owns deterministic execution), **Verify** (live-table checks before execution; drift detection interrupts and returns control to the agent). Ablations isolate each phase's contribution across 24 episodes and two model families, with paired unassisted baselines and counterfactual replay analysis.

## Results
Headline numbers above: +16 mean points from control inversion; reliability (multi-run consistency) improves more than mean score, which is the metric that matters for production industrial workflows.

## Relevance to Our Domain
A concrete, quantitative answer to a recurring theme in our agent-infrastructure notes: LLMs should interpret, deterministic systems should execute and verify, and control must return to the model the moment reality shifts. It complements the minimal-runtime argument (framework does safety/persistence/state; model does judgment) and the ECDD contract-governance pattern — together they sketch a consensus architecture for trustworthy industrial agents. Cross-link: agent execution-integrity guards and verifier-in-the-loop notes.

## References
- Paper: https://arxiv.org/abs/2612.23805
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.23805
