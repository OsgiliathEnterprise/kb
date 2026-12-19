---
title: 'Memory Matters, but Retrieval Is Not Enough: An Empirical Study of Memory
  Systems'
diataxis: Explanation
domain: ai-machine-learning
topic: agent-architecture
source: 'arXiv: Memory Matters, but Retrieval Is Not Enough: An Empirical Study of
  Memory (arXiv:2611.35997)'
source_url: https://arxiv.org/abs/2611.35997
date: 2026-11-30
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- explanations
---
# Memory Matters, but Retrieval Is Not Enough: An Empirical Study of Memory Systems

## Overview

A matched empirical comparison of a stateless baseline against three implemented memory systems — **Mem0, Hindsight, and Acontext** — on interdependent tasks where later steps depend on earlier decisions, constraints, and intermediate results. 40 MemoryArena-based tasks × 3 LLMs × 3 repeated executions = **1,440 task-level observations**. The question it answers: do implemented memory systems actually improve performance on interdependent work, or do they mainly increase retrieval activity? (arXiv:2611.35997, cs.SE, 26 Nov 2026.)

## Problem Statement

LLM-based systems increasingly use external memory to retain and reuse information across iterative interactions — central to AI-supported software evolution and engineering workflows. But evidence was limited on whether *implemented* memory systems (as opposed to retrieved text in-context) improve outcomes on interdependent tasks, versus merely generating more retrieval activity that the model never uses.

## Experimental Design

- **Tasks**: 40 MemoryArena-based interdependent tasks (later subtasks depend on earlier ones).
- **Systems**: stateless baseline + Mem0, Hindsight, Acontext (three distinct memory architectures).
- **Models**: three LLMs; three repeated executions per cell.
- **Metrics**: partial progress, strict completion, Pass@k, position-specific and LLM-dependent effects, plus observable retrieval and *application* behavior (answer overlap, marked usage).

## Results

| System | Mean progress | Notes |
|--------|---------------|-------|
| Stateless baseline | 0.238 | — |
| **Mem0** | **0.316** | retrieves fewer records; conditional on successful retrieval, highest values on both application diagnostics |
| Hindsight | 0.311 | comparable progress gain to Mem0 |
| Acontext | +smaller | gain does not remain significant under task-level analysis; retrieves the *most* records but has the lowest answer overlap and marked usage |

- **Strict completion stays near the floor** for all systems — memory helps partial progress, not reliable end-to-end completion.
- Gains are **position-specific** (they emerge at particular subtask positions in the chain) and **LLM-dependent**: largest gains with GPT-5.5, no reliable gain with Gemini 3.5 Flash.

## Key Insight: Retrieval Volume ≠ Performance

Acontext retrieves more records than anyone but applies less of what it retrieves — lowest answer overlap and usage. Mem0 retrieves fewer records but, conditional on successful retrieval, has the highest application diagnostics. The amount of retrieved material is not the performance driver; **what gets used is**. This separates "retrieval activity" (an easy-to-measure proxy) from "retrieval utility" (the thing that actually moves task outcomes).

## Relevance to Our Domain

- Direct evidence for our memory-architecture thread (Leto's utility-centric framing, Jetriever's similarity→utility shift, TASK Memory's adoption problem): this study measures the same gap — retrieval without application — in *production memory systems* rather than in a single designed architecture.
- The LLM-dependence finding (Gemini 3.5 Flash gains nothing) warns against evaluating memory systems on one model: the memory/configuration pair must be evaluated together, as the authors conclude.
- Companion to *More Memory, Worse Agents* (error reproduction/anti-persistence): both show that adding memory changes behavior in ways raw progress metrics miss — here completion rates, there error persistence.

## References

- Paper: https://arxiv.org/abs/2611.35997
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.35997
- Related KB notes: [Leto: Utility-Centric Agent Memory](explanation-leto-utility-centric-agent-memory.md), [Jetriever: Utility over Similarity](../rag/explanation-jetriever-utility-memory-retrieval.md), [More Memory, Worse Agents](explanation-anti-persistence-agent-memory.md)
