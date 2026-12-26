---
title: SciProgramBench — Can Coding Agents Rebuild Scientific Software from Scratch?
diataxis: Explanation
domain: developer-tools-practices
topic: ai-coding-agents
source: arXiv
source_url: https://arxiv.org/abs/2612.26678
date: 2026-12-25
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- explanations
---
# SciProgramBench — Can Coding Agents Rebuild Scientific Software from Scratch?

## Overview
SciProgramBench is a benchmark that asks coding agents to **rebuild 25 real scientific software products from an empty repository**, using only public documentation (with optional execute-only access to the original). Its key design decision: grading scientific correctness separately from program behavior — because a scientific program can build, run, match its interface, and still return plausible-but-wrong numbers. No LLM judge is used; hidden executable test cases do the grading.

## Purpose
Existing coding benchmarks test isolated functions, scripts, or patches, or check whole programs only for build/run/interface conformance. For scientific software this is insufficient — numerical and domain correctness is the actual contract. SciProgramBench measures whether agents can reproduce that contract.

## Benchmark Specification
| Property | Value |
|---|---|
| Products | 25 real scientific releases across 6 domains |
| Product forms | CLI tools, Python libraries, desktop GUI applications |
| Starting state | Empty repository + public documentation |
| Optional access | Execute-only view of the original |
| Grading | 32,708 hidden test cases over 1,886 capabilities |
| Science-grounded cases | 4,825 checked against independent truth |
| Judge | Original release as executable reference (no LLM judge) |
| Models evaluated | 15 |

## Key Results (with access to the original)
| Agent | Pass rate (SciProgramBench) |
|---|---|
| Claude Opus 5.5 | 62.8% |
| GPT-6 Astra | 59.0% |
| GPT-6 Astra on ProgramBench (general programs, indicative comparison, different settings) | 87.7% |

The ~25-point gap between scientific and general-purpose programs quantifies how much harder numerically-correct reconstruction is than interface-correct coding.

## Interpretation
- Behavior and science are graded **separately**, so reports can distinguish "code runs" from "code computes the right thing".
- Hidden-case grading against an executable reference removes LLM-judge bias and reward hacking on the grader.
- Starting from empty repos with docs-only access measures documentation-driven reconstruction, the realistic scenario for reimplementing abandoned scientific tools.

## Relevance to Our Domain
- Adds a rigorous, no-LLM-judge evaluation datapoint to our coding-agent benchmark corpus (SWE-bench family measures patches; SciProgramBench measures full reconstruction with scientific correctness).
- Useful for setting expectations on "rebuild this legacy tool with agents" projects: best-in-class agents still fail ~37% of behavioral cases and much more on science-grounded cases.
- The executable-reference grading pattern is reusable for internal QA of agent-generated code where a reference implementation exists.

## Source Details
- Authors: Yuyang Wu et al. (17 authors); submitted 2026-12-16; subjects cs.SE and cs.AI.
- Additional result: among the science cases answered by Claude Opus 5.5, 16.7% were wrong, and no product was rebuilt in full.
- DOI: https://doi.org/10.48550/arXiv.2612.26678
- HTML: https://arxiv.org/html/2612.26678v1

## References
- Paper: https://arxiv.org/abs/2612.26678
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.26678?fields=title,citationCount,year
