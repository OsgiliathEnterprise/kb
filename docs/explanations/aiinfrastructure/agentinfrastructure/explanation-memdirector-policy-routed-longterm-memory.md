---
title: MemDirector — Policy-Routed Long-Term Memory Management for LLM Agents
diataxis: Explanation
domain: ai-infrastructure
topic: agent-infrastructure
source: arXiv (2612.29028)
source_url: https://arxiv.org/abs/2612.29028
date: 2026-12-20
keywords:
- knowledge-base
- agent-infrastructure
- ai-infrastructure
- explanations
---
# MemDirector: Instance-Conditioned Policy Routing for Adaptive Long-Term Memory Management

## Overview
Most long-term memory systems for LLM agents (the write/retrieve/fuse/answer pipelines that let an agent retain information across sessions) are hand-tuned: prompt engineering and workflow wiring are crafted per scenario, so every new task type or memory profile forces another round of policy engineering. MemDirector reframes memory management as **learned policy selection over a finite, executable decision space**: a router picks a structured "skill" configuration per instance, and a shared pipeline executes it. This trades free-form prompting for verifiable, data-driven control of memory behaviour.

## Problem Statement
Scenario-specific memory pipelines work well *in their target setting* but brittle elsewhere: memory characteristics (conflicts, topic drift, staleness) and task requirements change, yet the policy — how to write, deduplicate, retrieve, fuse, answer — stays fixed or is hand-edited. Free-form LLM orchestration of memory operations is flexible but neither finite nor verifiable.

## Key Contribution
- **Formulation**: long-term memory management as *instance-conditioned policy specialization* over a shared space of executable decisions.
- **Structured skill vector**: the router selects six discrete policy slots — writing preference, conflict policy, topic policy, retrieval mode, fusion policy, answer policy — each dispatched to a stage of a shared execution pipeline. Control is therefore enumerable and auditable, unlike free-form instructions.
- **Faceted Memory Units (FMUs)**: a common representation substrate; related or conflicting units are linked through persistent main/secondary topic links, so any skill configuration executes on the same substrate.
- **Router training**: initialized from utility-ranked teacher demonstrations, then fine-tuned with **GRPO** using end-to-end QA utility and format compliance as rewards (optimal skills are never annotated directly).
- **Results**: on the full 120-row MemoryAgentBench set, a single data-source-agnostic prompt achieves the best score on 7 of 10 data sources, macro-average **0.450** — **+17.5 points** over the strongest reproduced system-level baseline.

## Technical Approach
Two coupled parts: (1) a fixed execution pipeline whose stages implement the six policy slots, operating over FMUs with topic-link structure; (2) a learnable router conditioned on the memory context and the downstream question, emitting the skill that routes each stage. Because outputs are structured selections rather than prose, compliance is checkable and the search space is finite — an appealing property versus "prompt an LLM to manage the memory store" designs.

## Relevance to Our Domain
Directly applicable to agent infrastructure platforms: it shows how to replace bespoke memory-pipeline glue with a trained, inspectable policy router — a concrete answer to the maintenance burden of scenario-specific memory systems (a recurring pain in frameworks like MemGPT/Letta-style stacks). Pair with the companion note on decision-value memory selection (VAM, arXiv:2612.29081), which tackles the *which-memory* side of the same problem.

## References
- Paper: https://arxiv.org/abs/2612.29028
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.29028
- Benchmark: MemoryAgentBench (120-row test set, 10 data sources)
