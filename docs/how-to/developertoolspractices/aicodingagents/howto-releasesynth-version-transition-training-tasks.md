---
title: 'ReleaseSynth: Scaling Data from Software Evolution for Long-Horizon Coding
  Agents — Building Training Tasks from Version Transitions'
diataxis: How-to Guide
domain: developer-tools-practices
topic: ai-coding-agents
source: 'arXiv: ReleaseSynth: Scaling Data from Software Evolution for Long-Horizon
  Coding (arXiv:2612.01824)'
source_url: https://arxiv.org/abs/2612.01824
date: 2026-12-02
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- how-to
---
# ReleaseSynth: Scaling Data from Software Evolution for Long-Horizon Coding Agents — Building Training Tasks from Version Transitions

## Overview

ReleaseSynth is a data pipeline that turns software release history into executable training tasks for long-horizon coding agents. Where existing agent training data centers on single pull requests or small code units, ReleaseSynth works at the grain of *version transitions*: it decomposes each transition into individual changes, extracts feature seeds from them, and synthesizes those seeds into runnable tasks with reference solutions.

## Problem Statement

Coding-agent evaluation is expanding from issue resolution toward long-horizon software development, but training data still mostly consists of single-PR or small-unit tasks. Software releases capture development at a coarser grain and highlight core features — yet a whole version transition is too large to serve directly as one training task. There was no systematic way to convert release-level evolution into appropriately-sized, executable training instances.

## Key Contribution

- A three-stage pipeline: decompose version transitions → extract feature seeds → synthesize executable training tasks.
- Scale demonstrated at dataset level: 8,604 version transitions from 6,062 repositories yield 45,262 tasks; reference solutions have a median of 400 changed lines across 7 files — genuinely multi-file, release-scale work.
- A teacher-model rollout stage (DeepSeek-V4.1-Flash-1017 with Claude Code as teacher) successfully rolls out 19,461 of the tasks.
- Measurable fine-tuning gains on three Qwen models across multiple long-horizon benchmarks, including gains over a larger base model.

## How to Apply (pipeline steps)

1. **Collect version transitions.** Gather release pairs from public repositories (the paper's corpus: 6,062 repos, 8,604 transitions).
2. **Decompose each transition** into individual changes so that one task corresponds to one coherent change rather than a whole release.
3. **Extract feature seeds** from the decomposed changes — the functional intent that defines what the task must implement.
4. **Synthesize executable training tasks** from the seeds, producing task specifications plus reference solutions (median: 400 changed lines / 7 files).
5. **Roll out with a teacher model.** Use a strong model pair (e.g., DeepSeek-V4.1-Flash-1017 + Claude Code) to produce successful rollouts; keep the tasks that complete successfully (19,461 of 45,262 in the paper).
6. **Fine-tune target models** on the rolled-out tasks and evaluate on long-horizon suites (DeepSWE, SWE-Bench Pro, Terminal-Bench, NL2Repo-Bench).

## Results

- Fine-tuning Qwen3.6-27B, Qwen3.6-35B-A3B, and Qwen3.8-27B on ReleaseSynth data improves all three on DeepSWE v1.1; Qwen3.6-27B rises from 13.3% to 33.3% (+20.0 pp).
- Training on feature implementation additionally lifts Qwen3.6-27B by +12.1 pp on SWE-Bench Pro v2, +12.6 pp on Terminal-Bench 2.1, and +10.5 pp on NL2Repo-Bench — surpassing the larger base Qwen3.8-27B.

## Relevance to Our Domain

This is a concrete recipe for teams that want to build their own long-horizon coding-agent training data from real software evolution instead of scraping issue trackers. The key design insight — releases are the right grain, but must be decomposed into per-change feature seeds — generalizes beyond the paper's corpus. Code and data: https://github.com/DonaldLamNL/ReleaseSynth

## References

- Paper: https://arxiv.org/abs/2612.01824
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.01824
- Authors: Man Ho Lam, Chaozheng Wang, Zongjie Li, Ting Peng, Yulun Wu, Hange Liu, Jen-tse Huang, Terry Yue Zhuo, Michael R. Lyu (published 2026-12-01)
