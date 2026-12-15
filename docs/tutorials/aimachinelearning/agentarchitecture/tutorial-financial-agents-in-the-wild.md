---
title: Financial Agents in the Wild — Tutorial on Architectures, Evaluation, Open
  Challenges
diataxis: Tutorial
domain: ai-machine-learning
topic: agent-architecture
source: arXiv
source_url: https://arxiv.org/abs/2612.18915
date: 2026-12-14
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- tutorials
---
# Tutorial: Understanding Agentic Systems Through Finance

## What This Covers

This arXiv tutorial paper (cs.CL/cs.AI, December 2026) is a learning-oriented walkthrough of modern agentic systems using **finance as the stress-test domain**. It is structured as a conference tutorial with an expert panel, and reads as a curated syllabus: agentic foundations → architectural patterns → financial agent architectures → automated quantitative-research pipelines → benchmarking and live evaluation → open problems. It is the best current single entry point for the KB's agent coverage because finance forces every hard agentic question (reliability, governance, autonomy limits) into the open.

## Learning Path (paper's structure)

### Part 1 — Foundations and architectural patterns of agentic systems
The tutorial first establishes what makes a system *agentic*: planning, tool use, memory, and multi-step execution loops, and the recurring architectural patterns used to assemble them.

### Part 2 — Financial agent architectures
How those patterns specialize in finance: research agents, trading/decision agents, and the wiring between market data, model reasoning, and execution.

### Part 3 — Automated research pipelines for quantitative finance
Agentic automation of the quant research loop: hypothesis → backtest → validation, and where automation currently breaks (overfitting, look-ahead bias, irreproducible results).

### Part 4 — Benchmarking and live evaluation
Static financial benchmarks vs **live evaluation** — the tutorial argues financial agents uniquely require evaluation against live or realistically simulated markets, since offline benchmark scores decay fast and invite contamination.

### Part 5 — Expert panel: open problems
Practitioners and researchers debate five recurring issues, useful as a checklist for any deployed agent system:
1. **Evaluation** — no accepted way to score long-horizon financial agents
2. **Reliability** — error compounding over long runs
3. **Governance** — who is accountable for agent-initiated actions
4. **Reproducibility** — seeds, data snapshots, market-state dependence
5. **Limits of autonomy** — where human approval gates must stay

## Suggested Exercises (derived)

- Take one agentic pattern from Part 1 and sketch its failure modes under each of the five panel topics.
- For a pipeline you know (CI/CD automation, ticket triage), ask which parts could be scored by a static benchmark and which would need live evaluation — the finance framing makes the boundary obvious.

## Relevance to Our Domain

The KB's tutorials/aimachinelearning track needs learning material that goes beyond single-agent loops; this tutorial's five-point open-problem checklist (evaluation, reliability, governance, reproducibility, autonomy) transfers directly to the enterprise agent deployments covered elsewhere in the KB, and its live-evaluation argument reinforces the KB's stance on contamination-aware benchmarking.

## Paper Metadata

- Authors: Enrico Santus, Ioana Baldini (2 authors)
- Submitted: 11 Dec 2026 (v1, 73 KB); primary subject cs.CL, cross-list cs.AI
- Length: 2 pages plus references — a conference tutorial proposal/syllabus, not an empirical study; calibrate expectations accordingly (the value is the curated structure and the panel's open-problems checklist)
- DOI: 10.48550/arXiv.2612.18915; license: CC BY-SA 4.0

## References

- Paper: https://arxiv.org/abs/2612.18915
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.18915
- Related KB notes: `ai-machine-learning/agent-frameworks`, `tutorials/aimachinelearning/agent-architecture`
