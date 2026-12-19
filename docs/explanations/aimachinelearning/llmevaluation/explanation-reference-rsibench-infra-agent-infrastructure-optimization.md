---
title: 'RSIBench-Infra: Can Agents Optimize Their Own Training and Inference Infrastructure
  at Production Scale?'
diataxis: Explanation
domain: ai-machine-learning
topic: llm-evaluation
source: 'arXiv: RSIBench-Infra: Can Agents Optimize Their Own Training and Inference
  Infrastructure (arXiv:2611.24395)'
source_url: https://arxiv.org/abs/2611.24395
date: 2026-11-19
keywords:
- knowledge-base
- llm-evaluation
- ai-machine-learning
- explanations
---
# RSIBench-Infra: Can Agents Optimize Their Own Training and Inference Infrastructure at Production Scale?

## Overview
RSIBench-Infra is a benchmark that tests whether AI agents can optimize *their own* training and inference infrastructure end-to-end — not just isolated kernels — under realistic production workloads. It targets a practical component of recursive self-improvement: agents making the ML stack faster and cheaper.

## Problem Statement
Existing agent-driven optimization benchmarks focus on single software layers (typically kernels), so it was unknown whether agents can deliver validated, end-to-end performance gains on production-scale training and inference deployments.

## Key Contribution
- A benchmark of **20 training and inference tasks** spanning diverse model families and modalities.
- Deployments scale up to **32 accelerators**, covering both **NVIDIA GPUs and Ascend NPUs**.
- Agents begin from runnable baselines built from official recipes and may modify the stack at **engine, kernel, and instruction levels**.
- An **OCI image-layer submission protocol** captures agent changes for reproducible deployment; evaluation is independent and measures end-to-end performance under task-specific quality constraints.
- Headline result: across all tasks, **66.2% of results exceed a 1.10× validated speedup**.

## Technical Approach
The benchmark fixes runnable, recipe-derived baselines, then lets agents edit the software stack freely. Submissions are packaged as OCI image layers so any change set can be redeployed and measured identically. Independent evaluators enforce quality gates (so speedups cannot be bought with degraded model quality) and measure validated end-to-end speedup rather than micro-benchmarks.

## Results
- 66.2% of task results exceed 1.10× validated speedup — current agents *can* improve production-scale training/inference.
- Remaining gaps: discovering effective optimization strategies, and translating *local* improvements into *end-to-end* gains, remain hard.

## Ecosystem
The paper (Wu et al., 22 pages, Nov 2026 — Tsinghua-affiliated team incl. Wei-Ying Ma, Ya-Qin Zhang, Jingjing Liu, Hao Zhou) is part of an RSIBench family targeting components of recursive self-improvement: **RSIBench-Data** (arXiv:2607.25886) benchmarks agents as *data-centric* researchers inside a fixed post-training stack, while RSIBench-Infra benchmarks the *systems* side. Project page: https://rsibench-infra.github.io/

## Review & Rebuttal Insights (OpenReview sub. 12412, Nov 2026)
- **Composition:** 20 jobs = 16 serving + 4 training (SFT, GRPO, distillation) across 8 engines; chat/image/video/speech/world-model/robot-action models from 1.7B to 2.8T parameters, 1–32 accelerators (NVIDIA H20, Ascend 910B2, up to 4 machines). Each agent gets 8 hours from an official-recipe baseline and may change anything down to low-level instructions. The grader never loads the submitted container layer; it checks quality (long-context answers, reference-output closeness, speech intelligibility, loss curves) **before** speed counts, and an LLM judge scans trajectories for cheating — four faster-but-incorrect submissions scored zero.
- **Trial-level numbers:** 6 agent–model configurations × 120 trials; 57 verified runs exceeded 1.10×, best configuration above threshold on 60% of tasks. 36/57 wins came from code/kernel changes, 18 from configuration tuning alone; 70.8% of trajectories completed full profile–diagnose–edit–validate loops.
- **The optimization "skill" guide is not load-bearing:** removing the authors' playbook *improved* the Lite-Set median (1.205× vs 1.126×) — agents discover substantive optimizations without hints.
- **Harness ≈ model:** holding GPT-6 Astra fixed, Codex hit 1.54× on Qwen3.8-27B while OpenCode failed the quality gate outright (0×). The leaderboard ranks model–harness bundles; the top two configurations tie at 10.67/20 tasks across three full runs — single-run rankings are not statistically stable.
- **No tail-latency cheating:** every >1.10× run also cut p99 latency (6.3–16.1%). Baselines sit at just 35.2–67.2% of analytical speed-of-light, and the top agent's anchored SOL Score was 0.5548 (baseline anchored at 0.5) — substantial headroom remains.
- **FP8 / long-context additions:** MiMo-7B FP8 SFT at 1.318× (Kimi K3); Qwen3-4B 32K-context GRPO at 1.281× by rebalancing rollout GPUs to relieve KV-cache pressure.
- **Scope correction:** reviewers pushed back on the recursive-self-improvement framing; the revised manuscript removes "Their Own" from the title and scopes each trial as a *single-pass* infrastructure optimization under fixed workload/correctness constraints — successive self-improvement rounds remain future work.

## Relevance to Our Domain
This is the reference point for "can coding/ML agents optimize serving and training stacks?" — directly relevant to LLM serving operations, GPU fleet engineering, and agent-infrastructure roadmaps. The OCI-layer submission protocol is also a reusable pattern for reproducible agent-submitted infrastructure changes.

## References
- Paper: https://arxiv.org/abs/2611.24395
- OpenReview (reviews + rebuttal): https://openreview.net/forum?id=y8fVaDC7vK
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.24395
