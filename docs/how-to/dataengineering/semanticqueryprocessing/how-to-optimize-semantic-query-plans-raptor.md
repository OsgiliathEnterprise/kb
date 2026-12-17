---
title: RAPTOR — How to Optimize Semantic Query Plans with an Agent-Driven Optimizer
diataxis: How-to Guide
domain: data-engineering
topic: semantic-query-processing
source: 'arXiv: Agent-Driven Optimization for Semantic Query Plans (arXiv:2612.26961)'
source_url: https://arxiv.org/abs/2612.26961
date: 2026-12-17
keywords:
- knowledge-base
- semantic-query-processing
- data-engineering
- how-to
---
# How to Optimize Semantic Query Plans with RAPTOR

## Goal

Find high-performing **semantic query plans** — trees combining LLM-powered operators (semantic map/filter/join/aggregate) with relational operators — for queries over large unstructured datasets, without the poor plan quality and heavy optimization overhead of current semantic query optimizers. RAPTOR replaces the fixed, one-rewrite-at-a-time optimizer loop with a **frontier-LLM agent that explores datasets, writes plans, and learns trade-offs iteratively**.

## When You Need This

Semantic query engines (querying unstructured data with LLM operators) face a combinatorial plan space *plus* complex, non-analytic cost trade-offs: pushing a filter before a semantic join saves LLM tokens but may drop recall; operator order changes accuracy, not just latency. Classical cost-model optimizers and even recent semantic optimizers (e.g., MOAR) apply one predefined optimization at a time — they miss the best plans and burn budget getting there.

## Procedure

1. **Frame optimization as agentic search, not algorithm application.** Give the LLM agent three activities it interleaves: (a) *iteratively explore the dataset* (schemas, sample contents, cardinalities), (b) *execute candidate plans and observe performance*, (c) *write new semantic query plans*, including **several high-potential rewrites per iteration** rather than a single predefined transformation.
2. **Open up the optimization space.** Support both **operator-level** rewrites (swap prompt strategy, model choice, or execution mode within one semantic operator) and **plan-level** rewrites (reorder, pushdown, merge, factor common subplans). Predefined-algorithm optimizers can't exploit interactions across these levels.
3. **Instrument with fine-grained metrics.** Track per-operator cost, token spend, latency, and quality contributions so the agent can reason about *interactions between operators* — the coarse end-to-end metrics that baselines rely on hide which rewrite actually helped.
4. **Maintain a cost–quality Pareto frontier** across explored plans and steer search toward regions where the frontier still moves; log frontier-improvement rate as a search-efficiency KPI.
5. **Reuse the agent's learned trade-offs** within the search: the agent accumulates observations (e.g., "for this dataset, pre-filtering with a cheap relational predicate before the semantic join dominates") and proposes better rewrites from them.

## Measured Results (vs. MOAR, state-of-the-art optimizer)

- **Quality**: in 28% of queries, RAPTOR's plans beat *every* plan on MOAR's frontier, avg **1.12×** quality improvement; averaged over the remaining queries, **3.79× lower cost** than a MOAR plan of similar quality.
- **Search efficiency**: **58%** of RAPTOR's explored plans improved the Pareto frontier vs. **23%** for MOAR; optimization incurred **6.05× lower cost** and **2.89× lower latency**.

## Pitfalls

- Agent-driven search still pays in LLM calls for plan proposal/execution — budget the optimization phase and monitor frontier-improvement rate to know when to stop.
- Fine-grained per-operator metrics are not optional decoration; without them the agent optimizes blind and degenerates into random plan sampling.
- Quality on semantic operators is stochastic: evaluate candidate plans with repeated execution or sufficient samples before promoting them to the frontier.

## References

- Paper: https://arxiv.org/abs/2612.26961 (cs.DB)
- Baseline: MOAR (semantic query optimizer)
- Related: [[explanation-anytime-valid-llm-evaluation-adaptive-generation-depth]], [[how-to-llm-guided-index-tuning-vector-search]]
