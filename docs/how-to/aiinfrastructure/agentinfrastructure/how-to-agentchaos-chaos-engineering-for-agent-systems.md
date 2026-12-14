---
title: 'AgentChaos: Chaos Engineering for Agent Systems via Programmatic Fault Injection'
diataxis: How-to Guide
domain: ai-infrastructure
topic: agent-infrastructure
source: arXiv
source_url: https://arxiv.org/abs/2608.06790
date: 2026-08-07
keywords:
- knowledge-base
- agent-infrastructure
- ai-infrastructure
- how-to
---
# AgentChaos: Chaos Engineering for Agent Systems via Programmatic Fault Injection

## Overview

AgentChaos adapts the chaos-engineering discipline — deliberately injecting faults into a live system to expose fragility — to LLM-based agent systems. The core insight is that every agent system, regardless of framework, talks to LLM providers through the same HTTP API layer. By intercepting and modifying API responses at that shared boundary, you can probe how your agent degrades under real-world API failure modes (server errors, truncated responses, corrupted tool calls) without touching the agent's source code at all. The paper ships a systematic fault taxonomy and an evaluation harness that demonstrates every agent system tested degrades under injected faults — with pass@1 dropping by as much as 50 percentage points.

## Problem Statement

- Agent systems depend on LLM APIs for every response; those APIs can fail in subtle ways (500 errors, truncated content, corrupted tool-call fields)
- Faults propagate through downstream agents and cause task failure in production
- Existing fault-injection methods are offline, require source-code modification, or cannot target specific response fields
- Robustness evaluation has no standard fault taxonomy, so different fault types and their downstream impact are hard to compare

## Key Contribution

- **Non-intrusive runtime injection**: faults are injected at the shared LLM HTTP layer, so any agent system can be tested without code changes
- **Structured fault taxonomy**: crash, omission, and value faults applied to both content fields and tool-call fields
- **Trigger verification**: each injected fault is verified as actually triggered, and untriggered tasks are filtered out — preventing underestimation of fault impact
- **Broad empirical evaluation**: 65 fault configurations across multiple agent systems, benchmarks, and backbone LLMs
- **Diagnosis benchmarking**: existing fault-diagnosis methods achieve below 53% accuracy on fault type and below 56% on fault step

## Technical Approach

1. **Interception layer**: sit between the agent system and the LLM provider at the HTTP boundary
2. **Fault specification**: select a fault type (crash/omission/value) and a target field (content or tool call), plus a trigger probability/schedule
3. **Runtime modification**: responses are altered in flight per the specification
4. **Trigger verification**: confirm the fault actually fired for each task; discard tasks where it did not, so measured degradation is attributable to the fault
5. **Downstream measurement**: measure task success (pass@1) and run fault-diagnosis pipelines to see which fault and at which step the system fails

## Results

- All evaluated agent systems degrade under fault injection; pass@1 drops by up to 50 percentage points
- Robustness ranking is consistent across backbone models — robustness is driven by system implementation, not model capability
- Fault diagnosis remains a weak point: &lt;53% accuracy identifying fault type, &lt;56% identifying the fault step

## Relevance to Our Domain

For anyone operating multi-agent systems in production, this is a practical recipe for reliability testing: you do not need to re-implement fault injection inside each agent framework — a single shared HTTP interception point covers all of them. The finding that robustness is a property of the *system* rather than the *model* should shift engineering investment toward harness-level fault tolerance (retry logic, response validation, graceful degradation) rather than expecting a stronger model to absorb API failures. It also quantifies the gap in automated fault diagnosis, which is the natural next step for agent observability tooling.

## References

- Paper: https://arxiv.org/abs/2608.06790
- PDF: https://arxiv.org/pdf/2608.06790
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2608.06790
