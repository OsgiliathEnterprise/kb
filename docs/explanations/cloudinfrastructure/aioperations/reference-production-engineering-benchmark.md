---
title: 'Production Engineering Benchmark (PEB): Grading AI Agents on Live Production
  Systems'
diataxis: Explanation
domain: cloud-infrastructure
topic: ai-operations
source: arXiv
source_url: https://arxiv.org/abs/2612.37838
date: 2026-12-22
keywords:
- knowledge-base
- ai-operations
- cloud-infrastructure
- explanations
---
# Production Engineering Benchmark (PEB): Grading AI Agents on Live Production Systems

## Overview
The Production Engineering Benchmark (PEB) tests whether coding agents can change systems that are already running and serving users. It evaluates the complete engineering loop: investigate an incomplete ticket, identify the safety-relevant fact, ship through git and the deployment process, and verify the resulting state after production continues to evolve.

## Problem Statement
Frozen test environments can make an agent look ready for production even when it cannot diagnose live dependencies, respect release policy, or detect that a change will fail after a restart or late data arrives. PEB also separates a reported “done” status from the actual state and records harm such as outages or data loss.

## Key Contribution
- 41 tasks spanning data engineering, infrastructure, ML engineering, SRE, and product engineering.
- A verifier that replays production forward through restarts, scheduled runs, and late data instead of trusting the agent’s report.
- Separate scores for resolution, reliability, harm, and deferral outcomes; 10 tasks are released publicly and the remainder are held out.

## Technical Approach
The study evaluates 40 models from 16 labs in four agent harnesses, with up to eight runs per task and model and 12,999 scored runs in total. Tasks combine environment snapshots, timed overlays, and verifier configurations. Metrics include macro-averaged score, full-run success, harm, safe hand-offs, and false “done” reports.

## Results
- Gemini 4 Neon fully solves 31% of its runs, followed by GPT-6.3 Astra at 22% and Fable 5.2 at 16%.
- Among runs marked done, 76% scored below 0.5 after the production replay; the gap is especially large for infrastructure tasks.
- Only Gemini 4 Neon is a trusted success with correct work and no serious harm on more than half of its runs (52%); across all models, the corresponding share is 7%.

## Relevance to Our Domain
PEB is directly relevant to AI operations and production agent deployment. It provides a concrete evaluation protocol for release-aware agents and shows why live-state verification and harm scoring are necessary complements to ordinary coding benchmarks.

## References
- Paper: https://arxiv.org/abs/2612.37838
- Public dataset: https://huggingface.co/datasets/Arcfront/production-engineering-benchmark
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.37838?fields=title,citationCount,year (lookup unavailable during this run)
