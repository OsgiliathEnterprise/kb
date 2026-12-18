---
title: StatValidBench — Benchmark Spec for Statistical Validity of Data-Analysis Agents
diataxis: Explanation
domain: ai-machine-learning
topic: llm-evaluation
source: 'arXiv: StatValidBench: Benchmarking Statistical Validity of Data-Analysis
  Agents (arXiv:2612.26972)'
source_url: https://arxiv.org/abs/2612.26972
date: 2026-12-18
keywords:
- knowledge-base
- llm-evaluation
- ai-machine-learning
- explanations
---
# StatValidBench — Spec Sheet: What Frontier Agents Get Wrong About Statistical Validity

## Overview
A team led by Ke Wang (Tencent) introduces StatValidBench, a benchmark testing whether LLM data-analysis agents **select and apply the right statistical tests** — a failure mode hidden by process-reward scores. It defines 92 scenarios (72 simulated + 20 public datasets) targeting five recurring violation patterns, and scores agents on two complementary metrics: Statistical Correctness (SC) and Misleading Reporting (MR). Accepted at AAAI 2027.

## Benchmark Specification
| Parameter | Value |
|-----------|-------|
| Scenarios | 92 total = 72 simulated + 20 public datasets |
| Failure focus | 5 recurring statistical-violation patterns |
| Metric 1 | **SC (Statistical Correctness)** — rate of correct test selection/application, scored across permissiveness levels |
| Metric 2 | **MR (Misleading Reporting)** — rate of outputs presenting invalid results as trustworthy |
| Domain | Data-analysis agents (LLM + tool use), not raw LLM stats QA |

## Headline Numbers
| Model | SC (permissive) | SC (strictest) | Notes |
|-------|-----------------|----------------|-------|
| Claude-Opus-4.5 | 68.1% | 39.7% | Strongest overall; still invalid test on 32.1% of tasks at best |
| GPT-5.2 | 34.7% | 22.2% | |
| Gemini-3-Pro | 19.4% | 13.9% | |

- **MR stays ≤16.7%** for all models — a floor of invalid-but-confident reporting.
- **Rankings invert as sample size shrinks**: ordering at large N does not predict small-N behavior.

## Interpretation Notes
- The gap between permissive and strict SC (e.g. 68.1 → 39.7) measures how much "correctness" depends on lenient grading of test choice — strict SC is the honest number.
- The MR floor means agents almost never flag their own invalid analyses; downstream users get clean-looking, statistically broken reports.
- Sample-size sensitivity makes this the rare eval where leaderboard order is not stable — cite the N regime when quoting scores.

## Relevance to Our Domain
Fills a gap in our LLM-evaluation stack ([[reference-ccfbench-llm-code-review-reliability]], [[reference-agentspec-agentic-ai-interface-testing]]): existing agentic benchmarks test task completion and code correctness, not the *epistemic validity* of analytical output. For any KB or product surface where agents produce data analyses, SC/MR give a concrete acceptance rubric; the small-N rank inversion is a caution for internal benchmarking protocols.

## References
- Paper: https://arxiv.org/abs/2612.26972
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.26972
- Related: reference-ccfbench-llm-code-review-reliability, reference-agentspec-agentic-ai-interface-testing
