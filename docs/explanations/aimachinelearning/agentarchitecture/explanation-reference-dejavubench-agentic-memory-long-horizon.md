---
title: 'DejaVuBench: Do Agents Learn from Experience over Ultra-Long Horizons?'
diataxis: Explanation
domain: ai-machine-learning
topic: agent-architecture
source: 'arXiv: DejaVuBench: Do Agents Learn from Experience over Ultra-Long Horizons?
  (arXiv:2612.10884)'
source_url: https://arxiv.org/abs/2612.10884
date: 2026-12-08
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- explanations
---
# DejaVuBench: Do Agents Learn from Experience over Ultra-Long Horizons?

## Overview
DejaVuBench (2026-12-08) is a benchmark for **agentic memory at ultra-long horizons**: does an agent actually get better with accumulated experience across a very long task stream, or does its memory system quietly accumulate poison? Its headline finding inverts the usual diagnosis — current memory systems retrieve well but **fail at staleness management**, with staleness rates up to **65.3%**: outdated facts are faithfully retained and can override fresher evidence.

## Problem Statement
Existing agentic memory benchmarks evaluate short-horizon recall with few tasks and few trials, so they don't expose whether memory designs that work at a few dozen interactions still function when memory is tested repeatedly and continuously over long stretches.

## Benchmark Specification (lookup table)

| Dimension | Value |
|---|---|
| Tasks | 1,260 memory-augmented software engineering tasks |
| Horizon | up to **780 interaction turns** per evaluation stream |
| Evaluation axes | six axes |
| Protocol | **three-level memory evaluation** protocol |
| Core metrics | memory contribution · retrieval accuracy · staleness rate |

### The three metrics, defined
- **Memory contribution** — how much the memory system improves task success vs a no-memory control.
- **Retrieval accuracy** — whether the *right* memory is surfaced when queried.
- **Staleness rate** — how often outdated/contradicted memories are retained and injected, overriding newer evidence.

## Task Suites & Protocol (from paper §3)
- **Six ultra-long-horizon suites**: data science, financial and API workflows, operational ticketing, algorithmic optimization, and software engineering — streams process **6–35M new tokens per run** (far exceeding a 1M-token context window), with **mid-stream policy changes** and irrelevant "noise" tasks injected to test memory hygiene.
- **Two transfer settings**: *cross-task* (sequence of related tasks, persistent memory across sessions, vs an in-context/compaction control) and *cross-attempt* (repeated attempts at the same task, e.g. SWE-Bench-Verified-Hard, EdgeBench-Lite, SWE-Marathon) testing whether agents distill lessons from failures.
- **Systems compared**: external memory (file store, mem0, agent-native memory in Claude Code/Codex) vs in-context learning, across **nine frontier and open-weight models**.

## Key Results
- **Retrieval accuracy is high** across evaluated systems — recall itself is largely solved.
- **Staleness rates reach 65.3%** — the binding constraint is *which version of the truth* the memory system insists on, not whether it can find things.
- **External memory reduces exploration cost but does not consistently improve task success** — agents reuse incorrect rules, outdated procedures, and task-specific conclusions, becoming "more efficient at following an unsuccessful approach".
- **Early errors propagate**: unvalidated retained conclusions are reused without verification, so memory arms show far greater seed-to-seed variance than the memory-free control.
- **Memory-based self-improvement is not guaranteed** — retaining experience does not consistently beat independent (Best-of-N) sampling; benefits depend on model capability and on the detail/frequency of verifier feedback.
- Implication: long-horizon memory progress should be measured by staleness/consistency maintenance, not recall accuracy alone.

## Relevance to Our Domain
For anyone building agent memory (vector stores, episodic logs, KB-backed agents): add staleness as a first-class metric — invalidation on contradiction, time-scoped facts, and supersession tracking matter more than retrieval tuning at production horizons. The three-level protocol and 780-turn streams are a template for regression-testing your own memory stack.

## References
- Paper: https://arxiv.org/abs/2612.10884
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.10884
