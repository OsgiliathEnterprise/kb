---
title: StatValidBench — Benchmark Spec for Statistical Conclusion Support in Data-Analysis
  Agents
diataxis: Explanation
domain: ai-machine-learning
topic: llm-evaluation
source: 'arXiv: StatValidBench: Benchmarking Statistical Conclusion Support in Data
  Analysis Agents (arXiv:2612.26972)'
source_url: https://arxiv.org/abs/2612.26972
date: 2026-12-18
keywords:
- knowledge-base
- llm-evaluation
- ai-machine-learning
- explanations
---
# StatValidBench — Spec Sheet: Do Data-Analysis Agents' Conclusions Follow From Their Data?

*Editorial note (2026-12-18): re-grounded against the arXiv v1 text after an audit; an earlier version carried a fabricated SC/MR metrics table and venue claim.*

## Overview
You, Hu, Zhou and colleagues introduce StatValidBench, which tests the **context-to-conclusion chain**: operational success (code executes, workflow completes) does not guarantee the final statistical conclusion follows from the data under the stated study conditions. Their companion scaffold, **StatValidAgent**, raises answer support across every model and setting tested.

## Benchmark Specification
| Parameter | Value |
|-----------|-------|
| Simulation tasks | **72 controlled tasks across six statistical settings**, answer keys recomputed from prespecified executable analyses |
| Public-data tasks | **20**, keys confirmed by statistical experts from complete task + reproducible analysis records |
| Primary comparison | **6 models** (Claude Opus 4.7, DeepSeek V4 Pro, Gemini 2.5 Flash, GPT-4o mini, GPT-5 mini, Qwen3 Coder Next) × Generic Agent vs StatValidAgent = 432 paired runs; full grid 4×4×92 = 1,472 runs |
| Comparator scaffolds | Generic Agent, CodeAct, ScienceAgentBench Self-Debug |
| Metric | **Answer support** — did the reported conclusion follow from the data under stated conditions |
| Protocol rigor | All scenario parameters and random seeds frozen before formal runs; scoring audited by two statistically trained reviewers |

## Headline Numbers
- StatValidAgent raises answer support from **320/432 (74.1%) to 369/432 (85.4%)** across the six models on simulation tasks, with **positive aggregate gains for every model and every statistical setting**.
- Against the three comparator scaffolds (four models), StatValidAgent achieves the **highest observed support for each model** on both simulation and public-data tasks.
- Paired per-model gains are large (e.g. Gemini 2.5 Flash 54/72→66/72, +16.7 pp; Qwen3 Coder Next 42/72→61/72, +26.4 pp).

## StatValidAgent Design (why it helps)
A design-aware, tool-using workflow: **reconstruct the statistical target → execute an analysis → record decision-relevant evidence → verify the evidence-to-answer link before finalization**. The verify-before-answer step is the differentiator versus code-execution scaffolds.

## Interpretation Notes
- The benchmark's teeth come from prespecified executable answer keys — the grader cannot be gamed by a confident narrative.
- Same scaffold ranking on public data as on simulations suggests the gain is not simulation-specific.

## Relevance to Our Domain
Fills a gap in our LLM-evaluation stack ([[reference-ccfbench-llm-code-review-reliability]], [[reference-agentspec-agentic-ai-interface-testing]]): existing agentic benchmarks test task completion and code correctness, not the *epistemic validity* of analytical output. For any KB or product surface where agents produce data analyses, the support-rate protocol + evidence-to-answer verification step is a concrete acceptance rubric.

## References
- Paper: https://arxiv.org/abs/2612.26972
- Related: reference-ccfbench-llm-code-review-reliability, reference-agentspec-agentic-ai-interface-testing
