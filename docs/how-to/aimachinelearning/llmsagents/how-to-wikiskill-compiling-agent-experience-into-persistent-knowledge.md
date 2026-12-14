---
title: WikiSkill — Compiling Agent Experience into Persistent Knowledge for Skill
  Evolution
diataxis: How-to Guide
domain: ai-machine-learning
topic: llms-agents
source: arXiv
source_url: https://arxiv.org/abs/2608.27454
date: 2026-08-27
keywords:
- knowledge-base
- llms-agents
- ai-machine-learning
- how-to
---
# WikiSkill — Compiling Agent Experience into Persistent Knowledge for Skill Evolution

## Overview

WikiSkill is a framework that makes agent skill evolution *cumulative* by co-evolving skills with a persistent knowledge base (a "wiki"). Instead of letting the lessons from each optimization round evaporate, it continuously compiles raw execution experience into durable, structured knowledge that later skill updates build on. The result: agents improve progressively across iterations rather than re-deriving insights from scratch every time.

## Problem Statement

- Recent work can automatically discover reusable skills (packaged instructions + workflows) from agent experience, letting agents adapt through interaction
- But the *insights* that guide skill development stay scattered across optimization histories — they are never consolidated into a form that subsequent iterations can systematically reuse
- Each round of skill discovery effectively starts from zero knowledge about what was already learned

## Key Contribution

- **Three-layer separation**: raw execution experience, accumulated knowledge (the wiki), and executable skills are kept as distinct artifacts with defined relationships between them
- **Continuous consolidation loop**: after each round of task execution, experience is distilled into the wiki; skill updates then draw on both fresh experience *and* the consolidated wiki
- **Skills complement model scaling**: larger models generally benefit more from evolved skills, but a smaller model equipped with good skills can outperform a substantially larger model without them — skill quality partially substitutes for parameter count
- **Cross-model transferability**: evolved skills transfer across models and even across model families; in some settings, skills evolved by *other* models beat self-evolved ones
- **Ablation evidence**: removing the persistent wiki (keeping only per-round experience) degrades results — accumulation itself is what drives the gains

## Technical Approach

1. **Execute** tasks with the current skill set and collect raw execution traces/experience
2. **Consolidate** that experience into the persistent wiki — extracting generalizable lessons, not just task-specific facts
3. **Update skills** using both the new experience and the accumulated wiki knowledge
4. **Repeat**: each iteration's wiki becomes the starting point for the next, so knowledge compounds over time

The design principle is a pipeline of *experience → knowledge → skill*, where the middle layer (knowledge) is what makes evolution cumulative rather than amnesiac.

## Results

- Consistently outperforms state-of-the-art skill-evolution methods across diverse benchmarks and models
- Beats no-skill baselines in most model-benchmark settings
- Evolved skills transfer effectively across models/families; cross-model evolved skills can outperform self-evolved ones
- Ablations confirm the persistent knowledge layer is critical, not incidental

## Relevance to Our Domain

Directly relevant to agent infrastructure design:

- **Skill libraries need a memory layer**: if you build an agent that learns from its own runs (see also our notes on GSE and OpenForgeRL), WikiSkill's argument is that the *consolidation step* — compiling scattered experience into structured, queryable knowledge — is what separates compounding improvement from repeated re-derivation
- **Skills as a scaling lever**: the finding that small model + good skills can beat large model + no skills matters for cost planning; investing in skill/knowledge infrastructure is an alternative axis to model size
- **Transferability reduces per-model cost**: if skills evolved on one model family work on another, you amortize the evolution cost across your whole fleet of agents

## References

- Paper: https://arxiv.org/abs/2608.27454
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2608.27454
