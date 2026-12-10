---
title: 'Bash-Only Agent Harness: Token Economics of Deleting 90% of Your Tools'
diataxis: Explanation
domain: ai-machine-learning
topic: agent-architecture
source: TheNewStack / AI Engineer CODE 2026
source_url: https://thenewstack.io/bash-only-agent-harness/
date: '2026-12-09'
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- explanations
---
# Bash-Only Agent Harness: Token Economics of Deleting 90% of Your Tools

## Overview
Google DeepMind staff engineer **Philipp Schmid** reduced his personal coding agent from **16 dedicated tools + 12,400 tokens** of system instructions/tool definitions to **a single Bash tool + 574 tokens** — and per-task cost roughly halved while benchmark scores stayed in the same band (**69.4%–74.9%**). Presented at AI Engineer CODE 2026 ("I deleted 90% of my harness — and it got better"). Core thesis: *"Models will keep eating the harness"* — infrastructure built to compensate for last year's model weaknesses becomes pure token overhead.

## The experiment
Schmid rebuilds a coding-agent harness from scratch roughly every six months. Latest comparison: **~350 tasks** (coding, knowledge work, terminal commands) on a **fixed model (Gemini 4 Argon)** across **four harnesses**:

| Harness | Score | $/task | Notes |
|---|---|---|---|
| Bash only | **74.9%** (best) | **$5.33** (highest) | long turns, lower cache hits |
| Bash + media viewer | 72.7% | **$2.33** (cheapest) | 3.82M tok/task, **89% cache hit** (best) |
| Structured tools (×2 variants) | 69.4–~72% | up to $4.68 | dedicated filesystem tools |

Key detail: **scores alone do not distinguish the harnesses** — the cost column does. Schmid ran each task **only once per harness**, so the small score differences may be noise; the cost gap is the robust signal.

## Where the tokens go
- **Turn fragmentation is the killer.** The same repo edit took **~10 turns via dedicated read/edit tools vs 2 turns** with one inline Bash script — **~10× the tokens** for an identical outcome.
- On a DeepSWE task, the structured-tool harness used **47 model calls / 4.2M tokens** where Bash alone used **18 calls / 1.7M tokens**.
- Dedicated file tools force **one edit per turn**: parallel reads help exploration, but every change round-trips through the model loop. Bash lets the model **batch the whole edit procedure** — e.g., write one Python script that applies all changes in a single execution.
- **Why Bash-only is paradoxically pricier than Bash+media:** fewer, longer turns shift work into cache-miss territory; adding the media viewer dropped average tokens 5.3M → 3.82M/task and lifted cache hit rate to 89%. The media tool exists for a concrete gap (`cat screenshot.png` floods context with binary data the model can't see — a tool that returns the image as an image is justified).

## Savings depend on model capability
Same prompt in the Pi harness, default tools vs Bash-only:
- **Gemini 3.5 Flash:** no savings — it translates its file-tool procedure into `cat`/inline-script shell commands action-for-action (same model calls, tool calls, tokens).
- **Gemini 4 Carbon:** Bash pays off strongly — **2.2–3.7 commands per Bash call** vs Flash's **1.3–1.8**; uses ripgrep to locate code, then a single Python script for all edits; consumed ~**1/3** the tokens of its dedicated-tools run.
- Metric worth stealing: **commands per Bash call** as a proxy for whether the model can plan a procedure ahead instead of re-entering the agent loop per action.

## Harness mechanics that replaced whole tool categories
- **Subagents:** a CLI agent can invoke another instance of itself through Bash and track progress on the filesystem — no dedicated subagent tool needed.
- **Planning/memory:** the filesystem plus Bash covers to-do lists and state tracking.
- **Long-running processes:** the Bash tool runs in a clean subshell; an async parameter resolves the tool call after a threshold and hands back a **file handle to streamed logs** the agent can poll later (web-dev dev servers, etc.).
- Schmid's caveat: bare Bash is **hard to audit for security risk**; he suggests a thin TypeScript abstraction over commands for developer oversight.

## Design rules to extract
1. **Re-audit tools and system prompt with every model release** — a rule that once taught the model now describes what it already does; delete it and re-run the task.
2. **Measure $/task and tokens/task, not just accuracy** — harnesses that tie on score can differ ~2× in cost.
3. **Keep a tool only when it fills a capability Bash cannot** (image viewing being the canonical example).
4. Expect the harness to shrink each model generation; budget a re-benchmark cadence (Schmid plans to repeat his experiment in six months).

## Diagram
![Mid-2025 vs 2026 harness, four-harness cost table, model-capability dependence](bash-only-harness-economics.svg)

## References
- The New Stack report: https://thenewstack.io/bash-only-agent-harness/
- Original talk (transcript + frame-by-frame): https://ai.engineer/talks/AnUH-wLTizU-i-deleted-90-my-harness-it-got
- Talk video: https://www.youtube.com/watch?v=AnUH-wLTizU
- Independent cost breakdown of the talk: https://intelligentartifact.com/posts/measure-what-your-coding-agent-spends-to-pass/
- Related notes: [[explanation-anatomy-of-an-agent-harness]], [[explanation-harness-design-coding-agents]], [[explanation-second-half-harness-design-agents-to-bots]], [[reference-harness-leverage-ladder]], [[explanation-agent-harness-effect-on-safety]]
