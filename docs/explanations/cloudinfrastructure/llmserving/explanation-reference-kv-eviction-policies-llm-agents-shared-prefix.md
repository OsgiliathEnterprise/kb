---
title: 'Evaluating KV-Cache Eviction Policies for LLM Agents: The Effect on the Shared
  System Prompt'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: Evaluating KV-Cache Eviction Policies for LLM Agents: The Effect on
  the Shared (arXiv:2612.00909)'
source_url: https://arxiv.org/abs/2612.00909
date: 2026-12-02
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# Evaluating KV-Cache Eviction Policies for LLM Agents: The Effect on the Shared System Prompt

## Overview

A systematic evaluation of seven published KV-cache eviction policies on recorded sessions of SWE-agent (a coding agent), with memory accounted the way a real serving engine accounts it — the shared system prefix counted once for all sessions, not per session. The central finding: generic eviction policies silently evict the shared system prompt, and that destroys the agent's ability to call its tools.

## Problem Statement

LLM agents run long sessions that all begin with the same system prompt holding instructions and tool documentation. With prefix caching, the serving engine stores this shared prefix once; evicting it from one session frees no memory at all — but that session loses the documentation needed to issue valid tool calls. Published eviction policies treat every cached token identically against the memory budget, so they remove the shared prefix like any other text.

## Evaluation Setup (Reference Data)

| Dimension | Value |
|-----------|-------|
| Policies evaluated | 7 published KV-cache eviction policies |
| Workload | Recorded SWE-agent sessions |
| Models | Qwen2.5 and Llama-3.1 families, 1.5–14B parameters |
| Memory accounting | Shared prefix counted once across all sessions (serving-engine semantics) |
| Stress condition measured | Session retains 1/8 of its cache |

## Key Findings

- At the one-eighth-cache stress point, four policies (the ones that select tokens by attention or by position) keep at most **14% of the shared prefix**, after which the model can rarely recall how to call its tools.
- Under prefix caching, keeping the whole shared prefix costs **no extra memory per session** and lets the model recall its tool documentation in nearly every case.
- Keeping the prefix improves command-format compliance (next commands following the format documented in the system prompt) by **10–22 percentage points** on three of the models tested.
- For five of the six policies tested for history recall, protecting the prefix **never significantly lowers** recall of facts from the session's own history (the input after the shared prefix).

## Practical Implication

A serving engine with prefix caching should exclude the shared system prefix from eviction entirely: the memory cost is zero and the agent-side benefit is large (tool-call recall plus valid command formatting). This is a lookup-ready rule for anyone configuring KV-cache limits on agent workloads.

## Relevance to Our Domain

Complements the existing KB note "Which Eviction Policy Should an LLM Cache Use?" by adding the *agent* dimension: eviction policy choice matters not only for latency/throughput but for whether the agent can still function at all. The per-policy table above is directly reusable for serving-engine configuration guidance.

## References

- Paper: https://arxiv.org/abs/2612.00909
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.00909
