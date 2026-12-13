---
title: 'SpecBench: Evaluating Coding Agents on Specification-Driven Repository Generation'
diataxis: Explanation
domain: developer-tools-practices
topic: verification-evaluation
source: 'arXiv: SpecBench: Evaluating Coding Agents on Specification-Driven Repository
  Generation (arXiv:2612.13254)'
source_url: https://arxiv.org/abs/2612.13254
date: 2026-12-09
keywords:
- knowledge-base
- verification-evaluation
- developer-tools-practices
- explanations
---
# SpecBench: Specification-Driven Repository Generation Benchmark

## Overview
SpecBench measures what frontier coding agents can do when building software **from scratch**: given only a behavioral specification and an empty workspace, the agent makes every design decision and must produce a working repository. Unlike prior repo-level benchmarks, SpecBench leaks no module layout, no function signatures or types into the input, and grades submissions against requirement tests rather than a reference solution.

## Problem Statement
Repository-generation benchmarks so far undermine the "agent designs it itself" premise by including structural hints (layout, signatures, types) in the input document, or by comparing submissions to a reference implementation — neither reflects greenfield development from a natural-language spec.

## Benchmark Specification (lookup table)
| Parameter | Value |
|---|---|
| Tasks | 150 |
| Programming languages | 5 |
| Input to agent | behavioral specification + empty workspace (no layout/signature hints) |
| Test cases | 16,597 total, verifying via the declared public interface only |
| Granularity | requirements checked individually and across components |
| Capabilities | test cases grouped into 1,962 capabilities |
| Primary metric | **FCR** — functional completion rate = fraction of capabilities passing *all* their test cases |
| Models evaluated | six frontier LLMs, each under two agent scaffolds: **mini-swe-agent** (minimal bash-only) and a **production CLI agent** |
| Test structure | atomic unit tests of individual requirements + integration tests of workflows spanning several components |

## Key Findings
| Finding | Evidence |
|---|---|
| Capability-level vs problem-level gap | Best model: **Claude Opus 5 with mini-swe-agent** — **73.2% FCR** but resolves only **8.7%** of whole problems |
| Where code fails | Components individually mostly work; 1–2 behaviors break at **hand-offs between components** — code for the requirement exists but is wrong; in ~half of failed capabilities only a **single test case** fails |
| Self-verification trap | Agents write unit tests from the *same reading* of the spec as the implementation, so passing their own tests ends the session before the code is actually correct |

## Relevance to Our Domain
The definitive reference point for greenfield agent codegen capability, and a warning for our verification pipeline design: agent-authored tests share the agent's misreadings, so self-tested "green" is weak evidence. External, spec-derived acceptance tests and interface-level checks at component boundaries are the missing control — directly informs our CI gates for agent-generated repos and pairs with the process-adherence findings of arXiv 2612.12229.

## References
- Paper: https://arxiv.org/abs/2612.13254 (published 2026-12-08)
- Lead authors: Chuan Xiao, Zhengbo Jiao, Yiming Cheng, Juanxi Tian, Weiwei Xu, Bingxiang He et al. (Alibaba Group: AIDATA, Qwen / Alibaba Token Hub, DAMO Academy)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.13254
