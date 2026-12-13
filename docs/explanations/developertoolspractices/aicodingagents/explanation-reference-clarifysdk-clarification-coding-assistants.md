---
title: 'ClarifySDK: A Benchmark and Development Kit for Coding Assistants that Ask
  Questions'
diataxis: Explanation
domain: developer-tools-practices
topic: ai-coding-agents
source: 'arXiv: ClarifySDK: A Benchmark and Development Kit for Coding Assistants
  that Ask (arXiv:2612.04314)'
source_url: https://arxiv.org/abs/2612.04314
date: 2026-12-03
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- explanations
---
# ClarifySDK: A Benchmark and Development Kit for Coding Assistants that Ask Questions

## Overview
ClarifySDK is a benchmark plus development kit for coding assistants that **detect defective task descriptions and clarify them by asking questions** before writing code. It extends popular coding benchmarks (HumanEval, MBPP) with task-description variants that omit critical requirements, introduce ambiguities, or contain inconsistent specifications — shifting the challenge from "can you solve this program" to "can you notice the spec is broken and ask for what's missing?"

## Specification

| Component | Details |
|-----------|---------|
| Base benchmarks extended | HumanEval, MBPP |
| Defect types in description variants | omitted critical requirements; introduced ambiguities; inconsistent/contradictory specifications |
| Private test set | **206 coding tasks**, **1,414 task-description variants** (ambiguous, incomplete, contradictory, combined) plus their related well-specified versions |
| Interaction model | Assistant asks clarification questions to a **simulated user** before producing the implementation |
| Evaluation axes | (1) functional correctness of the final implementation; (2) efficiency of the clarification interaction (how many/targeted the questions are) |
| Development kit | Standardized interactive environment for implementing and evaluating different clarification strategies |

## What It Measures — and What It Deliberately Does Not
The benchmark is explicitly **not** about programming difficulty: the underlying tasks come from well-specified HumanEval/MBPP items. The discriminating signal is whether the assistant recognizes problematic requirements and asks targeted questions that elicit exactly the information needed for the intended implementation.

## How to Use It (from the paper's description)
1. Take a coding task whose description has been mutated into an ambiguous, incomplete, or contradictory variant.
2. Let your assistant interact with the simulated user via clarification questions.
3. Score both outcomes: does the final code pass functional tests, and how efficiently did the assistant acquire the missing information?

## Relevance to Our Domain
Most coding-agent benchmarks assume a complete, unambiguous spec — a failure mode that dominates real developer experience (vague tickets, contradictory requirements). ClarifySDK gives a standardized way to measure *clarification competence* separately from coding competence, and its devkit makes clarification strategies (when to ask, what to ask) directly comparable. Fits alongside the KB's notes on specification satisficing and agent overclaiming: asking good questions is the upstream defense against both.

## References
- Paper: https://arxiv.org/abs/2612.04314 (submitted 2 Dec 2026, cs.SE)
- DOI: https://doi.org/10.48550/arXiv.2612.04314
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.04314
