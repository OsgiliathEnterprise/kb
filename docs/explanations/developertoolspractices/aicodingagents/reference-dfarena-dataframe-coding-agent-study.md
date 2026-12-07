---
title: 'dfArena: An Empirical Study of Coding Agent Behavior in DataFrame Programming'
diataxis: Explanation
domain: developer-tools-practices
topic: ai-coding-agents
source: arXiv
source_url: https://arxiv.org/abs/2612.04701
date: 2026-12-02
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- explanations
---
# dfArena: Reference Card — Coding Agent Behavior in DataFrame Programming

## What It Is
An evaluation framework + empirical study for **agentic DataFrame programming**: natural-language-driven generation of pandas/Polars/Ibis/PySpark code and pandas workflow migration, including multi-round clarification with a user.

## Benchmark Composition
| Dimension | Coverage |
|---|---|
| Workloads | 472 curated, from DataAgentBench, PrepBench, PandasBench |
| Models | 5 |
| Agent harnesses | 3 |
| Backends | pandas, Polars, Ibis, PySpark |
| Metrics | correctness, human-agent interaction behavior, failure mechanisms, API cost |

## Headline Findings (lookup table)
1. **Bottleneck migration with capability**: as models get stronger, failures shift from *code implementation* → *requirement interpretation*. With clarified requirements, backend differences (pandas vs PySpark vs Polars vs Ibis) are a near-non-issue for the strongest model.
2. **Clarification cuts both ways**: user clarifications help agents resolve vague requests, but **imprecise replies hurt — especially strong models**. A reusable "clarification skill" improved the weaker model's accuracy and gave **zero gain** to the strongest (it apparently already embodies those clarification behaviors).
3. **Economics**: when budget allows, stronger models give better *value* on harder workloads (cost-per-solved-task improves with capability on hard tasks).

## Operational Guidance Derived
- Invest in the quality of the **initial requirement statement** and in precise replies to agent questions; with frontier models, ambiguity in *your* answers is now the dominant failure mode.
- Don't bolt generic clarification skills onto strong models — measure before adding scaffolding.
- Model/harness selection should be workload-difficulty-aware: cheap models are not automatically the value pick on hard analytical tasks.

## Relevance
Direct input to our coding-agent model-selection and harness-evaluation playbook (verification-evaluation and ai-coding-agents topics), and one of the few benchmarks that models the *human-in-the-loop clarification* dimension rather than one-shot codegen.

## References
- Paper: https://arxiv.org/abs/2612.04701 (Weizheng Lu et al., cs.DB/cs.SE, 2 Dec 2026, 24 pages, CC-BY 4.0; DOI: 10.48550/arXiv.2612.04701)
- Code & evaluation artifacts: https://github.com/luweizheng/dfArena (added by KB enrichment, 2026-12-07)
- Source benchmarks: DataAgentBench, PrepBench, PandasBench
