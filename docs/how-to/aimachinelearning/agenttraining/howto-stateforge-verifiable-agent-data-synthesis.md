---
title: 'StateForge: Synthesizing Verifiable Long-Horizon Data for Tool-Using Agents
  via State-Change Supervision'
diataxis: How-to Guide
domain: ai-machine-learning
topic: agent-training
source: 'arXiv: StateForge: Synthesizing Verifiable Long-Horizon Data for Tool-Using
  Agents (arXiv:2611.38108)'
source_url: https://arxiv.org/abs/2611.38108
date: 2026-12-02
keywords:
- knowledge-base
- agent-training
- ai-machine-learning
- how-to
---
# StateForge: Synthesizing Verifiable Long-Horizon Data for Tool-Using Agents via State-Change Supervision

## Overview
StateForge (Wenlong Fei et al., submitted 2026-11-27) is a framework that unifies **data synthesis, SFT, and RL** for tool-using agents around one idea: supervise on *observable state changes* rather than on tool-call traces. It produces 544 executable environments and 1,697 tasks (average 69 tool calls per task), and a 4B model trained with it reaches state-of-the-art results among specialized agent models on major tool-use benchmarks.

## Problem Statement
Synthesizing long-horizon training data for tool-using agents needs two things that are hard to get:
1. **Reachable goals** — tasks whose objectives can actually be achieved in the environment.
2. **Verifiable outcomes** — a way to check completion that doesn't depend on one specific execution path.

Existing approaches fail on both: successful tool calls don't prove task completion, and reference-call matching (comparing against a gold trajectory) wrongly rejects valid alternative executions.

## How It Works (the pipeline)
1. **Build executable environments with explicit state spaces.** Each environment exposes tools for *querying* state and *transforming* state — the state is inspectable, not just observable through text.
2. **Run dependency-guided tool workflows** inside the environment. Executing these workflows yields **reachable state-change targets**: concrete end-states that are guaranteed achievable.
3. **Ground task synthesis in those targets.** Tasks are generated from (and validated against) reachable targets via task–target consistency checks, so every task has a verifiable definition of done.
4. **Synthesize trajectories in three modes, all preserving the same target:**
   - **Direct** — the complete goal is given up front.
   - **Progressive** — the goal is revealed in stages (longer-horizon planning pressure).
   - **Recovery** — recoverable environment perturbations are injected (robustness to partial failure).
5. **Use the shared target for both training phases:**
   - **SFT filtering:** exact state-change matching keeps only trajectories that actually achieved the required end-state.
   - **RL reward:** credit is given for *required* state changes and penalized for *unintended* modifications — a process-level, path-independent reward.

## Results
With only **4B parameters**, StateForge-trained models achieve SOTA among specialized agent models:
- **91.17%** macro-average success on τ²-Bench
- **43.33%** accuracy on DeepPlanning Shopping
- **27.25%** overall score on BFCL-v3 Multi-Turn

## Why This Matters for Agent Training Workflows
The key transferable pattern is *target-grounded synthesis*: generate tasks from verified-reachable end-states, then let the same target drive both trajectory filtering (SFT) and reward design (RL). This sidesteps the two classic failure modes — unreachable goals and path-dependent verification — and keeps SFT and RL consistent with each other by construction. The three-mode synthesis (Direct/Progressive/Recovery) is a cheap way to add horizon-length and robustness variation without new environments.

## References
- Paper: https://arxiv.org/abs/2611.38108
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.38108
- Related in this topic: CrossEnv (cross-environment task synthesis), the RLVR verifier notes
