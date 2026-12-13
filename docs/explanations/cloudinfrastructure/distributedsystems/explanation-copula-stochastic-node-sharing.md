---
title: 'Copula: Sound Sharing of Stochastic Nodes Across Runs of Agentic Systems'
diataxis: Explanation
domain: cloud-infrastructure
topic: distributed-systems
source: 'arXiv: Copula: Sound Sharing of Stochastic Nodes Across Runs of Agentic Systems
  (arXiv:2612.00629)'
source_url: https://arxiv.org/abs/2612.00629
date: 2026-12-06
keywords:
- knowledge-base
- distributed-systems
- cloud-infrastructure
- explanations
---
# Copula: Sound Sharing of Stochastic Nodes Across Runs of Agentic Systems

## Overview
Modern agentic pipelines (LLM calls, retrieval, sampling, tool calls) form *stochastic computation graphs* — like Pregel-style systems for probabilistic programming, but with side effects such as writing to external APIs. Copula is a caching layer that lets multiple runs of the *same* graph share prior work safely: it reuses results from earlier runs only when reuse cannot change the distribution over valid executions of the current run.

## Problem Statement
Two classical assumptions break for agentic graphs: (1) each run is independent (false — developers iterate by modifying programs and re-running them), and (2) graph nodes are pure (false — LLM and tool nodes mutate external state). Existing graph engines cache by input keys without asking whether an earlier result is *probabilistically compatible* with the current run. Reusing an incompatible result can silently corrupt the semantics of a sample, even though each individual LLM call looks correct in isolation.

## Key Contribution
- An **execution-aware notion of compatibility**: before reuse, Copula checks compatibility with respect to the *current execution's graph structure, operator semantics, and sampling state*, not just node inputs.
- **Soundness**: a proven correctness criterion guaranteeing that cached reuse does not alter the target distribution of valid executions; incompatible results are never reused.
- **Efficiency**: a lightweight fingerprinting scheme that makes the compatibility check cheap enough to sit in the hot path of a stochastic-graph engine.
- Prototype implementation evaluated against seven state-of-the-art agentic workloads.

## Technical Approach
Each stochastic node's result is tagged with a fingerprint of the execution context that produced it (graph version, operator semantics, sampling state). On a new run, a node's cached result is replayed only if its fingerprint is compatible with the current execution; otherwise the node re-executes. This is effectively *memoization with a soundness contract*, and it distinguishes Copula from ordinary prompt caches (which ignore distributional semantics) and from pure probabilistic-programming engines (which assume no side effects).

## Results
Across seven agentic workloads, Copula achieves up to 87.5% reuse of costly LLM and tool nodes while preserving execution correctness.

## Relevance to Our Domain
For agent infrastructure, this is the missing correctness layer under the ubiquitous "cache the LLM call" optimization: prompt/response caches are unsound under graph edits and side-effecting tools unless something like a compatibility fingerprint gates reuse. The fingerprint design (graph + operator + sampling-state tuple) is a reusable pattern for our own agent runtimes, checkpointing, and CI replay of non-deterministic pipelines — and its soundness framing pairs naturally with the reproducibility/observability notes in this topic.

## References
- Paper: https://arxiv.org/abs/2612.00629
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.00629
