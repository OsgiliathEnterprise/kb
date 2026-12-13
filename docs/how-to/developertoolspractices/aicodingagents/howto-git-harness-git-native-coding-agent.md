---
title: 'Everything Is a Commit: git-harness, a Git-Native Coding Agent Harness'
diataxis: How-to Guide
domain: developer-tools-practices
topic: ai-coding-agents
source: 'arXiv: Everything Is a Commit: git-harness, a Git-Native Coding Agent Harness
  (arXiv:2611.40368)'
source_url: https://arxiv.org/abs/2611.40368
date: 2026-12-01
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- how-to
---
# Everything Is a Commit: git-harness, a Git-Native Coding Agent Harness

## Overview
Production coding-agent harnesses keep reinventing five subsets of version control — session trees, file snapshots, context compaction, subagent worktrees, and memory folders. Because these subsystems live in *separate logs and mutable directories*, rewinding files desynchronizes conversation history and rewriting prefixes invalidates KV-caches. **git-harness** is an open-source, zero-dependency harness that instead builds directly on Git's object model and plumbing: every turn, workspace snapshot, offloaded tool output, and subagent branch becomes an **immutable Git object in an isolated namespace**, leaving the host repository untouched.

## Problem Statement
The fragmentation problem: a coding agent needs (1) session/turn history, (2) file snapshots for rewind, (3) context compaction with exact recall, (4) isolated subagent workspaces, and (5) persistent memory. When each is a separate mutable store, two failure modes appear — **rewinding files desynchronizes the conversation** (the transcript no longer matches the code), and **rewriting prompt prefixes invalidates KV-caches** (wasting prefill compute). The fix is to make all five *one* immutable, append-only store.

## How It Works (design you can adopt)
1. **Build on Git's object model + plumbing**, not on a higher-level VCS API. Every artifact is an immutable Git object.
2. **Isolate in a separate namespace** so the host repository is never touched — the harness's objects live alongside but independent of the user's commits.
3. **Represent everything as objects:** each agent turn, each workspace snapshot, each offloaded tool output, and each subagent branch.
4. **Get five properties for free from one store:**
   - Atomic conversation-and-code rewind (both move together because they're linked objects).
   - Append-only prompt prefixes (no prefix rewriting → KV-caches stay valid).
   - Exact recall of compacted history (the full object is still addressable).
   - Single-file Git bundle reproducibility (export the whole run as one `.bundle` for forensics/replay).

## Results / Benchmarks
On the **89-task Terminal-Bench v2.1 sweep** (compared against Pi):
- Task success: **79/89 vs 76/89** (p = 0.549 — statistically a match).
- Median duration: **68.5 s vs 72.9 s**.
- Mean API cost: **−16%** ($0.238 vs $0.282; median $0.150 vs $0.141).
- Overhead: only **0.55% median Git overhead**; valid forensic bundles exported on **all 89 runs**.

Across **240 cross-harness trials spanning four frontier models**, git-harness remains competitive (up to **14/15 on Opus 5.5** with the updated runtime) with **zero Anthropic timeouts**, and the study shows where harness designs diverge in cost, latency, and failure modes.

- Code: https://github.com/HJSang/git-harness

## Takeaways for Harness Builders
- If your harness maintains separate mutable stores for history/snapshots/memory, you are paying a hidden cost in desync bugs and KV-cache invalidation — consolidating onto an immutable object store removes both.
- The Git-object approach gives reproducibility (single-file bundles) at ~0.5% overhead, which is cheap insurance for debugging and audit.
- Benchmark on a real task suite (Terminal-Bench) *and* run cross-model trials to expose harness-specific failure modes that single-model evals miss.

## Relevance to Our Domain
The KB has extensive notes on coding-agent harness design and context management. git-harness offers a concrete, open-source reference implementation of the "one immutable store" principle, with measured cost/latency/success numbers and forensic-replay tooling — directly applicable to anyone building or debugging agent harnesses.

## References
- Paper: https://arxiv.org/abs/2611.40368
- Code: https://github.com/HJSang/git-harness
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.40368
