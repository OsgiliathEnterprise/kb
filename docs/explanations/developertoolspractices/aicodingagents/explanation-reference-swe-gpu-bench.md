---
title: 'SWE-GPU-Bench: Can Language Models Solve Real-World GPU Software Engineering
  Tasks?'
diataxis: Explanation
domain: developer-tools-practices
topic: ai-coding-agents
source: 'arXiv: SWE-GPU-Bench: Can Language Models Solve Real-World GPU Software Engineering
  (arXiv:2611.41278)'
source_url: https://arxiv.org/abs/2611.41278
date: 2026-12-01
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- explanations
---
# SWE-GPU-Bench: Can Language Models Solve Real-World GPU Software Engineering Tasks?

## Overview
The first repo-level benchmark of language models on real-world GPU software engineering tasks, built from merged pull requests across 30 production GPU repositories. Accepted to the NeurIPS 2026 Evaluation and Datasets track. Its headline result: even the strongest evaluated model solves under 60% of tasks — GPT-6-Astra in an agent setting reaches 58.3%.

## Benchmark Specification
| Parameter | Value |
|-----------|-------|
| Tasks | 417, from merged PRs |
| Repositories | 30: CUTLASS, CCCL, FlashInfer, Triton, TensorFlow |
| Setup | Preconfigured environment; model receives a problem statement plus the repository at the base commit and generates a patch |
| Evaluation | The PR's own test commands judge the patch (fail-to-pass style) |
| Perf-Replay subset | Adds benchmark commands measuring speedups for patches that pass correctness tests |
| Task types | Bug fixes, feature implementations, performance optimizations |
| Multi-file breadth | >25% of tasks edit more than 4 files |
| Multi-language breadth | >50% of tasks edit files in two or more languages (CUDA kernels, C++ host code, Python bindings, build files, tests) |

## Leaderboard (frontier models, oracle and agent settings)
| Model / Setting | Task Success |
|-----------------|--------------|
| GPT-6-Astra (Codex CLI, agent) | 58.3% |
| GPT-6.1-Sol (Codex CLI, agent) | 58.0% |

Frontier open-weight and proprietary models were evaluated in both oracle (single-shot patch) and agent (interactive) settings; the two Codex-CLI agent configurations lead.

## Why This Benchmark Is Different
Existing GPU coding evaluations test isolated kernels, operators, or standalone CUDA programs. SWE-GPU-Bench instead asks whether a model can maintain real GPU repositories: changes span kernel code, host code, bindings, build systems, and tests simultaneously, and success is defined by the project's own CI-style test commands rather than a synthetic harness. The Perf-Replay subset additionally separates correctness from performance — a patch must pass correctness tests before its speedup is measured.

## Relevance to Our Domain
Our gpu-compute coverage has been systems-side (kernels, power, serving); this adds the software-engineering side: how capable current models are at the day-to-day work of GPU library maintenance. The &lt;60% ceiling on frontier models — and the multi-file/multi-language structure of real tasks (>25% touch >4 files, >50% span ≥2 languages) — is a useful calibration point for anyone planning AI-assisted kernel or CUDA development workflows, and a concrete gap statement against general SWE benchmarks.

## References
- Paper: https://arxiv.org/abs/2611.41278
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.41278
