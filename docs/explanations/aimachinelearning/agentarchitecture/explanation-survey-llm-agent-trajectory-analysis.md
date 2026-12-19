---
title: 'A Survey for LLM Agent Trajectory Analysis: From Failure Attribution to Enhancement'
diataxis: Explanation
domain: ai-machine-learning
topic: agent-architecture
source: 'arXiv: A Survey for LLM Agent Trajectory Analysis: From Failure Attribution
  to Enhancement (arXiv:2612.05702)'
source_url: https://arxiv.org/abs/2612.05702
date: 2026-12-03
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- explanations
---
# A Survey for LLM Agent Trajectory Analysis: From Failure Attribution to Enhancement

## Overview
Wang, Wang, Chen, Xie, Chen, Mu, Liu & Wang (arXiv:2612.05702, submitted 2026-12-03; accepted at IEEE Transactions on Software Engineering, vol. 52 no. 11, pp. 3406–3426) survey the emerging field of **trajectory analysis** for LLM agents — using execution traces to attribute failures and improve systems. The review covers **55 papers** published between early 2025 and April 2026 across software engineering, AI, and human-computer interaction, and maintains a regularly updated paper collection on GitHub.

## Problem Statement
LLM agents execute tasks autonomously through natural-language reasoning, multi-agent collaboration, and tool integration. Their nondeterministic decisions and complex interactions obscure the causes of failures in long execution trajectories — when an agent fails after 40 steps, *which* step caused it? Without reliable attribution, diagnosis and repair are guesswork, and benchmarks that don't capture this can't drive real improvement.

## Taxonomy: Five Dimensions
The survey organizes the literature around five dimensions:
1. **Failure taxonomy** — how agent failures are classified (four complementary taxonomic perspectives are identified).
2. **Failure attribution** — methods for locating the causal step(s) in a trajectory (four methodological paradigms).
3. **System enhancement and optimization** — what to do once failures are attributed (three families of enhancement strategies).
4. **Trajectory monitoring and analysis tools** — the instrumentation layer.
5. **Datasets and benchmarks** — the evaluation substrate, assessed for coverage of unrecoverable failures.

## Key Findings
- The field has progressed from simple LLM prompting ("ask a model to read the trace") through **causal inference**, **fine-tuned tracer models**, to **dynamic intervention** — but **step-level attribution accuracy remains limited**.
- Benchmarks still lack diversity; the notable shift is toward **full observability and annotation of unrecoverable failures** (failures that no retry or recovery strategy fixes), which are the ones that matter most in production.
- Classical software-engineering machinery — **fault localization, program repair, empirical methods** — is transferable to agent diagnosis and should be used rather than reinvented.

## Resources
- Curated, regularly updated paper collection: https://github.com/IcyFeather233/Awesome-LLM-Agent-Trajectory-Analysis
- DOI: 10.1109/TSE.2026.3717765

## Relevance to Our Domain
This is the map for anyone instrumenting production agents: what to log (full observability, including unrecoverable failures), how to attribute (the four paradigms, and the honest caveat that step-level accuracy is still limited), and what to do next (the three enhancement families). It pairs directly with this topic's behavioral-telemetry and fault-detection notes, and its borrowing of SE fault-localization methods reinforces the broader pattern in agent engineering: durable progress comes from applying mature software-engineering techniques to the new runtime.

## References
- Paper: https://arxiv.org/abs/2612.05702
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.05702
- DOI: https://doi.org/10.1109/TSE.2026.3717765
