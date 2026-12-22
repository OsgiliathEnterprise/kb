---
title: 'Decentralized Agent Swarms: How Do Agents Communicate and Coordinate?'
diataxis: Explanation
domain: ai-infrastructure
topic: agent-infrastructure
source: arXiv
source_url: https://arxiv.org/abs/2612.31265
date: '2026-12-22'
keywords:
- knowledge-base
- agent-infrastructure
- ai-infrastructure
- explanations
---
# Decentralized Agent Swarms: How Do Agents Communicate and Coordinate?

**Authors:** Haizhou Shi, Srijan Bansal, Zeyu Liu, Shrey Pandit, Yiran Zhao, Yang Li, Jiayu Wang, Shafiq Joty, and Semih Yavuz. **arXiv:** 2612.31265 (cs.AI, cs.LG, cs.MA), submitted 2026-12-18.

## Overview

Agent swarms are often presented as a way to scale inference-time computation through parallel exploration, mutual checking, and cumulative collaboration. This paper tests that assumption experimentally by separating three design choices: **communication**, **workspace**, and **integration** of agents' work. Its central finding is that more parallel activity does not automatically produce more cumulative progress; the organization of the swarm can matter as much as the richness of its message channels.

## Problem Statement

A team of coding agents can look busy while doing little that compounds: agents may verify one another rarely, overwrite or compete over file versions, and fail to build on the best result. At the same time, simply adding more agents or more communication channels can consume tokens without improving the final outcome. The paper addresses when swarms outperform a single worker and which organizational mechanisms make their parallelism useful.

## Key Contribution

- Systematically disentangles communication, workspace, and integration mechanisms across swarms of up to **eight coding agents**.
- Evaluates **two frontier and two open-weight models**, **five benchmarks**, and **two harnesses**.
- Shows that parallel work often fails to become cumulative: agents concurrently verify peers' work in fewer than **9%** of tasks, produce competing file versions in up to **77%**, and build on the winning version in at most **21%** of cases.
- Finds that swarm organization often matters more than communication richness: restricting frontier swarms to pull-request communication reduced average scores by less than **3%**, while sharing a workspace could improve scores by up to **2×**.
- Reports that explicit ownership and stopping rules reduced token consumption by **>33%** while preserving performance.

## Technical Approach and Results

The study compares swarms under different communication, workspace, and integration policies. Eight workers improved Qwen3.8-27B by **32%** on NL2RepoBench, compared with **19%** for GLM-5.3-Flash, suggesting that stronger individual workers leave less headroom for peer collaboration. Transferring communication guidance from stronger models improved a weaker swarm's reward by about **27 percentage points**, but benefits for stronger swarms were limited and inconsistent.

The evaluation also used **adjusted-horizon accounting** and **SimSwarm** to distinguish useful coordination from merely verbose exchanges. In one ablation, the largest contributor held **44–85%** of surviving code; an explicit ownership and stopping vote reduced tokens by about **one-third to one-half** at similar success. These are swarm- and benchmark-specific measurements, not universal coordination guarantees.

## Relevance to Our Domain

For agent infrastructure, the actionable distinction is between **adding agents** and **making their contributions accumulate**. Shared workspaces, explicit ownership, and stopping rules are organization-level controls that can improve both quality and token efficiency. This note complements the KB's multi-agent error-propagation and coordination-cost coverage by focusing on the infrastructure needed to turn parallel work into lasting progress.

## References

- Paper: https://arxiv.org/abs/2612.31265
- Full text: https://arxiv.org/html/2612.31265v1
- PDF: https://arxiv.org/pdf/2612.31265
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.31265
