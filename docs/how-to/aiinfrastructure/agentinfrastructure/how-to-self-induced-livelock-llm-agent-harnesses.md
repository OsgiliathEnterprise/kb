---
title: Self-Induced Livelock in LLM Agent Harnesses — Detection and Guarding
diataxis: How-to Guide
domain: ai-infrastructure
topic: agent-infrastructure
source: 'arXiv: Self-Induced Livelock in LLM Agent Harnesses (arXiv:2612.29384)'
source_url: https://arxiv.org/abs/2612.29384
date: 2026-12-18
keywords:
- knowledge-base
- agent-infrastructure
- ai-infrastructure
- how-to
---
# Self-Induced Livelock in Agent Harnesses — Spotting and Killing the Compaction Loop

## Overview
Xu, Liu, Liu and Lu study a failure mode specific to *harnesses* rather than models: when a coding agent's context-compaction replaces older messages with a summary, it can discard a file the model still needs; re-reading that file grows the context again, triggering another compaction that discards a different file. The agent reads the right files forever yet never sees them together. Replacing the LLM with a deterministic script that reads missing files and acts as soon as they are all present, the authors isolate loops that trap even this idealized agent — they call them **self-induced livelocks**, caused by the harness's own message-replacement policy.

## Problem Statement
Compaction is universal in agent harnesses (OpenClaw, Hermes, pi, and others), yet loop protection is heuristic (step/retry limits). The paper shows loop behavior is *predictable from harness code*: analyzing how much room a summary's list of completed steps leaves for the next step, plus request sizes measured in a calibration run, let the authors pre-register which settings would trap the script — predictions matched **60 of 62 outcomes**. Loops were reproduced in **six released harnesses**; four kept looping until external timers expired (180 s in the pi harness), and two only stopped on step/retry caps after oversized requests. In one run the Hermes harness sent **132 million input tokens** without producing a result.

## Key Contribution
- A formal account of when compaction-driven livelock occurs (completed-steps list crowds out the next step's payload), with pre-registered predictions validated at 60/62 accuracy.
- Empirical evidence across six public harnesses and real-world prevalence: across 20 harness repositories, an LLM classified **2,452 of 6,011 issue reports as loop-related**, and their share more than doubled from 2025Q1 to 2026Q3. After each of 46 shipped loop-limit changes (with ≥3 weeks follow-up), users still reported the targeted loop type — limits alone don't fix this.
- A **semantic progress monitor**: it flags "new text from previously unseen tool calls" or "writes with a new tool+arguments combination". On held-out settings it stopped **48/48 scripted loops**, let **48/48 control runs finish**, and forwarded **86.8–99.8% fewer tokens** on loops than unguarded runs.
- A calibration finding on pi: GPT-5-mini looped in **11/40 runs below** pi's own post-read size estimate and **0/40 above** it — compaction thresholds sitting near the working-set boundary are the danger zone.

## Procedure (How to Harden a Harness Against Livelock)
1. **Model your compaction budget.** Compute how much context remains for the *next* step after the summary's completed-steps list is written. If the residual is below the size of the files the task needs together, the harness can livelock regardless of model quality.
2. **Calibrate, don't guess.** Run the paper's recipe: instrument harness code + request sizes in a calibration run, and predict trap settings before raising loop limits. Predictions were 60/62 accurate, so this is actionable engineering, not folklore.
3. **Keep the compaction threshold away from the live working set.** If compaction fires near the size the agent just read (the pi experiment's "reference" point), loops appear below the reference (11/40) and vanish above it (0/40). Give the working set headroom.
4. **Add a semantic progress monitor, not just counters.** Loop counters and retry caps demonstrably fail in the field (46 shipped fixes, loops still reported). Detect genuine progress: unseen tool calls, or writes with a new (tool, arguments) combination. Halt or escalate when a window contains none.
5. **Cap token volume, not just steps.** A single livelocked run burned 132M input tokens before an external timer stopped it. Combine step caps with a token budget that the monitor can trip early (the reference monitor cut loop tokens by ~87–99.8%).
6. **Test with a scripted agent.** Replacing the model with a deterministic "read missing files, act when present" script exposes harness-induced loops without model nondeterminism — a cheap regression test for compaction changes.

## Relevance to Our Domain
Every agentic system we run (including coding agents with summarizing harnesses) is exposed. This paper reframes "agent stuck in a loop" from a model-quality complaint into a *verifiable harness property*, with a monitor design that is directly implementable in any loop-control layer.

## References
- Paper: https://arxiv.org/abs/2612.29384
- Related: Prefix-Cache Thrashing admission control (same vault, cloud-infrastructure/llm-serving) — both show harness/scheduler-level caps fix failure modes that per-request tuning misses.
