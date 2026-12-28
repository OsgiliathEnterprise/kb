---
title: 'CADFlow: Evaluating Multimodal Agents on Productivity Tasks via Professional
  CAD Workflows'
diataxis: Explanation
domain: ai-machine-learning
topic: llm-evaluation
source: 'arXiv: CADFlow: Evaluating Multimodal Agents on Productivity Tasks via Professional
  CAD Workflows (arXiv:2612.41332)'
source_url: https://arxiv.org/abs/2612.41332
date: 2026-12-24
keywords:
- knowledge-base
- llm-evaluation
- ai-machine-learning
- explanations
---
# CADFlow — Professional CAD Workflows for Multimodal Agents

## Overview

CADFlow is a benchmark for assessing whether multimodal agents can complete coherent, professional computer-aided-design workflows rather than isolated drawing operations. It is intended to expose long-horizon tool use, visual-spatial reasoning, and constraints from assembly and manufacturing that simpler CAD benchmarks miss.

## Problem Statement

Professional CAD work involves interdependent operations across drawings, specifications, and existing native projects. A model may produce plausible geometry while failing to preserve coherence across the full workflow or meet engineering requirements. Existing evaluations often focus on simple parts and isolated operations, leaving this gap hidden.

## Benchmark Specification

- **Scope:** 130 professional CAD assignments across five domains, including mechanical design, architecture, circuits, and PCB design.
- **Inputs:** Each assignment combines an engineering brief with heterogeneous materials such as drawings, specifications, and existing native CAD projects.
- **Agent task:** Coordinate interdependent operations in native CAD environments and deliver a coherent design.
- **Evaluation:** Programmatic checks of explicit constraints are combined with independent agent inspection.
- **Separate scores:** Functional correctness, engineering quality, and visual quality are scored independently.
- **Models evaluated:** Twelve frontier multimodal LLMs.
- **Project page:** https://cadflowbench.github.io/

## Results

Even the strongest agent reaches **71.93 out of 100**, and most agents score below 50. The reported pattern is that basic geometry can often be constructed plausibly, while long-horizon coherence and professional assembly/manufacturing requirements remain difficult.

## Relevance to Our Domain

CADFlow complements coding-agent and text-benchmark coverage by testing multimodal, tool-using agents on open-ended professional deliverables. Its separate functional, engineering, and visual scores are useful when designing evaluation rubrics for agents whose outputs must satisfy both executable constraints and human-quality judgments.

## References

- Paper: https://arxiv.org/abs/2612.41332
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.41332?fields=title,citationCount,year
- Project: https://cadflowbench.github.io/
