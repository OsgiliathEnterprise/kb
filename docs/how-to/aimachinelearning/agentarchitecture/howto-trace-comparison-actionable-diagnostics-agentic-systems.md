---
title: Trace Comparison for Actionable Diagnostics and Improvement of Agentic Systems
diataxis: How-to Guide
domain: ai-machine-learning
topic: agent-architecture
source: 'arXiv: Trace Comparison for Actionable Diagnostics and Improvement of Agentic
  Systems (arXiv:2612.04118)'
source_url: https://arxiv.org/abs/2612.04118
date: 2026-12-03
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- how-to
---
# Trace Comparison for Actionable Diagnostics and Improvement of Agentic Systems

## Overview
A method, deployed as **IBM AgMentor**, for diagnosing *why* an agentic system fails after a change (typically swapping a frontier LLM backbone for a smaller, cheaper production model). The core idea — **comparison analytics** — treats a successful run of a task as a demonstration and finds where a failed run of the same task *first diverges*. Comparing runs component by component localizes the earliest behavioral difference rather than a downstream symptom; pooling differences across runs surfaces recurring failure patterns with proposed changes that developers review, apply, and revalidate. (Accepted at IAAI 2027.)

## Problem Statement
Teams build agentic systems on frontier language models, then swap in smaller/cheaper models for production. Performance drops — but neither benchmark scores nor raw execution traces tell a developer *which part of the system* broke: the planner? the tool call? the memory retrieval? Raw traces are long and noisy; benchmarks give one number with no localization.

## Key Contribution
- **Comparison analytics**: pair a failed run with a successful run of the same task and diff them component by component to localize the *earliest* behavioral divergence (the root cause), not the downstream cascade.
- **Cross-run pooling**: aggregate divergences across many tasks to extract recurring failure patterns, each paired with a proposed system change.
- **Human-in-the-loop validation loop**: developers review proposed changes, apply them, and revalidate — so improvements are grounded in real task outcomes, not heuristics.

## Technical Approach
For each failing task, retrieve a successful run of the same task (from before the model swap, or from a control configuration). Align the two traces at component boundaries (planning steps, tool invocations, observations) and identify the first point where behavior differs materially. Record the divergence as (component, expected behavior, actual behavior). Pool divergences across tasks; clusters become candidate fixes (prompt edits, retrieval tweaks, guardrail additions, per-component model choices). Each fix is proposed to a developer, applied, and revalidated on the failing task set.

## Results
- Across **three agentic systems**, trace-guided changes improved both task success rate and run-to-run reliability.
- In a backbone-migration experiment (CUGA), comparison analytics recovered **~40% of the performance lost** on AppWorld when swapping backbones.
- Self-comparison (comparing runs against each other, no model swap) substantially improves **run-to-run consistency**, making it useful even without a migration event.
- The method is most effective when failures reflect *unreliable behavior* rather than fundamental capability gaps — the right diagnosis determines whether comparison analytics or a bigger model is the fix.

## Relevance to Our Domain
A directly adoptable diagnostic workflow for the KB's **agent architecture / evaluation** topic: it converts "our agent got worse after the model swap" from a vague regression into localized, reviewable change proposals. The "successful run as demonstration" pattern is reusable for any multi-component LLM system, and the reliability (run-to-run consistency) angle complements single-shot accuracy benchmarks.

## References
- Paper: https://arxiv.org/abs/2612.04118
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.04118
