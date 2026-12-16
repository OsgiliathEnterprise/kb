---
title: Endless-Harness — Wiring a Parallel Context Manager and On-Demand Skill Router
  into an Agent Framework
diataxis: How-to Guide
domain: ai-infrastructure
topic: agent-infrastructure
source: 'arXiv: Endless-Harness — Wiring a Parallel Context Manager and On-Demand
  Skill Router into an Agent Framework (arXiv:2612.22220)'
source_url: https://arxiv.org/abs/2612.22220
date: 2026-12-16
keywords:
- knowledge-base
- agent-infrastructure
- ai-infrastructure
- how-to
---
# Endless-Harness — Wiring a Parallel Context Manager and On-Demand Skill Router into an Agent Framework

## Overview
Long-horizon agents fail for two system-level reasons: session context blows past the window and pollutes it with stale tool outputs, and the skill library keeps growing until skill selection itself degrades. Endless-Harness attacks both as a *plugin to an existing agent framework* rather than a new framework: a Context Manager that compacts history off the critical path, and a Skill Router that retrieves task-relevant skills on demand via hybrid BM25+embedding search.

## Problem Statement
Growing session context and expanding skill inventories degrade both response quality and token economics. Prior approaches either re-architect the whole agent loop or compact context synchronously (adding end-of-task latency), and load skills eagerly whether or not they are relevant.

## Key Contribution
- **Asynchronous parallel compaction**: the Context Manager spawns an isolated forked process that performs context compaction concurrently with the main agent thread — end-of-task latency is unaffected.
- **Two-stage skill routing**: skills are selected by a hybrid BM25+embedding similarity search, and the selected skills are injected into the prompt as dynamic environment hints rather than being always-loaded.
- **Harness-level, training-free design**: no model or framework changes; both components plug into an existing agent framework.
- **Evaluated on three long-horizon agent benchmarks** with simultaneous gains in accuracy, token efficiency, *and* wall-clock time.

## How-To (Procedure)
1. Start from an existing agent framework — do not rebuild the loop; expose two hook points: (a) where session history would be assembled, (b) where skills/tools would be injected into the prompt.
2. Build the skill catalog: split the library into retrievable chunks, each with description + trigger conditions, then index each chunk under *both* BM25 and embedding similarity (dual retrieval modes).
3. Implement the Skill Router at hook (b): per task, run hybrid retrieval, keep only task-relevant skills, and inject them as dynamic environment hints instead of pre-loading everything.
4. Implement the Context Manager at hook (a): when history crosses a threshold, spawn a separate process holding a forked copy, let it compact asynchronously, and swap in the compacted history when the task finishes — keeping the main thread unblocked.
5. Measure all three axes — accuracy, token consumption, wall-clock latency — on at least two long-horizon benchmarks; improving accuracy while regressing latency means compaction leaked onto the critical path.

## Results
Across three long-horizon agent benchmarks, the plugin simultaneously improved response quality, reduced token consumption, and shortened wall-clock time — the paper highlights that both the asynchrony (parallel compaction) and the selective injection (on-demand skills) are needed; the gains come from removing *both* bottlenecks.

## Relevance to Our Domain
A concrete, framework-agnostic implementation pattern for our agent-infrastructure shelf (sits beside AgentMerge, TraceMetis, Harness Matters): treat context management and skill retrieval as infrastructure concerns that belong in the harness, run them off the critical path, and index skills like a search problem. Directly applicable to Hermes-style tool-heavy agent loops where tool-output bloat dominates the window.

## References
- Paper: https://arxiv.org/abs/2612.22220
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.22220
