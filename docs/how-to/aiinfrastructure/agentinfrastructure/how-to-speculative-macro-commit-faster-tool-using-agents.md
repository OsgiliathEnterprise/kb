---
title: 'Speculative Macro Commit (SMC): Reducing Latency of Tool-Using Agents'
diataxis: How-to Guide
domain: ai-infrastructure
topic: agent-infrastructure
source: arXiv
source_url: https://arxiv.org/abs/2609.03236
date: 2026-09-03
keywords:
- knowledge-base
- agent-infrastructure
- ai-infrastructure
- how-to
---
# Speculative Macro Commit (SMC): Reducing Latency of Tool-Using Agents

## Overview

Tool-using LLM agents are bottlenecked not only by model inference but by the serial action→observation loop: every tool call, environment transition, and observation blocks the next decision. SMC attacks this with a two-tier runtime design — a large authoritative **actor** model owns the official trajectory while a small fast **drafter** model continuously predicts *and pre-executes* future multi-action chains on an isolated environment snapshot. When the actor's actual next tool call matches the first drafted action, the remaining pre-executed steps (with their observations) are committed to the official trajectory in one go. Accepted at MLSP 2026; code is public.

## Problem Statement

- Single-step speculative actions (the "Speculative Actions" / SA baseline) only overlap *one* tool call with inference — multi-step action chains remain serial
- Wall-clock time of agent loops is dominated by environment round-trips, not token generation
- Naively pre-executing future actions risks diverging from the authoritative trajectory and corrupting state

## Key Contribution

- **Two-tier actor/drafter architecture**: Qwen3.5-27B INT4 as authoritative actor; Qwen3.5-4B as speculative drafter running on an isolated environment snapshot
- **Macro library of action skeletons**: recurring multi-action patterns mined from training traces, used at runtime to match the drafter's predicted chains — extending speculation beyond single steps
- **Commit-on-match rule**: only when the actor's next tool call equals the first drafted action are the remaining pre-executed draft steps (observations included) committed; otherwise the snapshot is discarded and no state corruption occurs
- **Measured gains**: on τ²-Bench Telecom, SMC matches sequential accuracy while cutting latency 10.23% vs SA and 18.59% vs sequential; on AppWorld it cuts wall time 7.7% vs SA and 44.9% vs sequential at a small task-completion cost

## Technical Approach

1. **Mine macros offline**: extract recurring multi-action skeletons from training traces into a macro library
2. **Run the drafter continuously**: the small model predicts future action chains against the macro library on an isolated environment snapshot, executing them speculatively
3. **Match at commit points**: compare the actor's actual next tool call with the first drafted action
4. **Commit or discard**: on a match, splice the pre-executed steps and their observations into the official trajectory; on mismatch, drop the snapshot and continue sequentially
5. **Keep the actor authoritative**: only the large model's decisions define the trajectory — speculation is pure latency hiding, not control transfer

## Results

- τ²-Bench Telecom: accuracy parity with sequential execution; −10.23% latency vs SA baseline, −18.59% vs sequential
- AppWorld: −7.7% wall time vs SA, −44.9% vs sequential, with a small reduction in task completion rate
- The gains come from reusing *multi-step* speculative execution — the incremental jump over single-step speculation is where the macro library pays off

## Relevance to Our Domain

- **Speculation as an agent-runtime primitive**: this generalizes speculative decoding (token level) and Speculative Actions (single tool call) to *chains* of actions — a pattern any latency-sensitive agent harness can adopt
- **Isolated snapshots are the safety mechanism**: pre-execution on a copy + commit-on-match is the same discipline as transactional execution; it makes aggressive speculation safe without changing the actor's policy
- **Macro libraries from traces** mirror learned caching: if your agents repeat tool-call sequences (search→read→edit patterns), mining them into reusable skeletons is a cheap, training-free latency win
- Pairs naturally with our Windowed-MTP note (speculative decoding at serving time) — SMC is the agent-loop-level complement

## References

- Paper: https://arxiv.org/abs/2609.03236
- Code: https://github.com/zeyuliu1037/speculative-macro-commit
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2609.03236
- Related work: Speculative Actions (arXiv:2510.04371); Act While Thinking / pattern-aware speculative tool execution (arXiv:2603.18897)
