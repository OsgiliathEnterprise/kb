---
title: SWE-Prime — Fewer Trajectories, Better Performance for Coding-Agent SFT
diataxis: How-to Guide
domain: software-engineering
topic: ai-assisted-dev
source: arXiv
source_url: https://arxiv.org/abs/2608.27449
date: 2026-08-27
keywords:
- knowledge-base
- ai-assisted-dev
- software-engineering
- how-to
---
# SWE-Prime — Fewer Trajectories, Better Performance for Coding-Agent SFT

## Overview

SWE-Prime is a **multi-granularity, two-stage data selection method** for supervised fine-tuning (SFT) of LLMs on software-issue-resolution trajectories. Its core insight: task success does not guarantee supervision quality — successful agent trajectories can still contain ineffective, redundant, or risky steps that poison SFT if used as-is. By filtering at both the trajectory level and the segment level, training on just **10% of resolved trajectories** outperforms training on the full dataset.

## Problem Statement

- Prior work improves LLMs' real-world issue resolution by building large-scale agent trajectory datasets and SFT-ing on *successful* trajectories
- But success ≠ quality supervision: a successful run may include wasted exploration, redundant edits, or risky intermediate steps
- Directly SFT-ing on such trajectories introduces noisy supervision and teaches the model to imitate undesirable problem-solving behaviors

## Key Contribution

- **Two-stage progressive filtering**: trajectory-level screening first (coarse), then segment-level selection within surviving trajectories (fine)
- **Trajectory-level criteria**: process quality, result quality, and data representativeness — selecting a high-quality *and* representative subset of successful trajectories
- **Segment-level criteria**: consecutive steps are grouped into semantic segments; each segment is scored on contribution to the final solution, learnability, and potential risk
- **Loss masking trick**: during SFT all segments remain in the sequence (context preserved), but only selected segments contribute to the loss — so the model sees full context while learning from curated parts

## Technical Approach (step by step)

1. **Stage 1 — trajectory screening**: score each successful trajectory on process quality, result quality, and representativeness; keep a high-quality representative subset
2. **Segmentation**: group consecutive steps within surviving trajectories into semantic segments
3. **Stage 2 — segment selection**: score each segment on (a) contribution to the final solution, (b) learnability, (c) potential risk; select the good ones
4. **SFT with loss masking**: keep all segments in context for every training example, but compute loss only over selected segments

## Results

- On SWE-Bench Pro: training on the 10% subset selected by SWE-Prime beats training on the full resolved dataset — relative gain up to **12.2%**
- On SWE-Bench Verified: same setup yields relative gains up to **24.2%**
- Fewer trajectories, better performance — data curation quality dominates raw volume

## Relevance to Our Domain

Practical guidance for anyone building or fine-tuning coding agents:

- **Success is a necessary but not sufficient filter**: if your SFT pipeline filters only on "did the agent solve the issue?", this paper says you're still ingesting noisy supervision. Add process-quality and risk criteria
- **Segment-level curation with loss masking** is an immediately reusable technique — it decouples "what context the model sees" from "what it's trained to imitate", which applies beyond SWE tasks (any trajectory-based fine-tuning)
- **10% subset beating 100%** reframes dataset budgeting: invest in selection criteria rather than collection volume when compute is constrained

## References

- Paper: https://arxiv.org/abs/2608.27449
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2608.27449
