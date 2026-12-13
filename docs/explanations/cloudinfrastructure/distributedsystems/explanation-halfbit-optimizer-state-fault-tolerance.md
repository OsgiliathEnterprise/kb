---
title: 'Half a Bit per Parameter: How Much Optimizer State Does Training Need to Survive
  a Failed GPU? — Fault Tolerance via Minimal Redundant Statistics'
diataxis: Explanation
domain: cloud-infrastructure
topic: distributed-systems
source: 'arXiv: Half a Bit per Parameter: How Much Optimizer State Does Training Need
  to Survive (arXiv:2612.00416)'
source_url: https://arxiv.org/abs/2612.00416
date: 2026-12-02
keywords:
- knowledge-base
- distributed-systems
- cloud-infrastructure
- explanations
---
# Half a Bit per Parameter: How Much Optimizer State Does Training Need to Survive a Failed GPU? — Fault Tolerance via Minimal Redundant Statistics

## Overview

Large-scale training jobs now fail every few hours, usually losing a single GPU or host. In the standard sharded-optimizer configuration, weights are replicated but optimizer state exists only once, split across GPUs with no second copy — so each failure destroys a shard of it. This paper measures how much redundant optimizer state training actually needs to survive such a failure, and presents HalfBit: a scheme that keeps 0.46 bits per parameter on another host's GPU (1/209 of a full copy) and rebuilds the lost shard after a failure, limiting damage to 2–3 steps of lag instead of ~100 steps of checkpoint rollback.

## Problem Statement

When a single GPU fails mid-training, existing recovery options are unsatisfying: roll back to the last checkpoint (losing potentially hundreds of steps), keep a full redundant copy of all optimizer state (expensive memory), or abandon the run's progress. The underlying question — how much of the optimizer state does training *actually* need to preserve? — had not been measured.

## Key Contribution

- A measurement framework quantifying failure damage as **lag**: the number of steps a failed-and-recovered run falls behind an uninterrupted run, plotted against redundant bits kept per parameter.
- The lag curve shows a **sharp knee between 0.05 and 0.5 bits/parameter** — beyond this range, extra redundancy buys almost nothing.
- A mechanistic explanation: the lost state matters because it supplies each update's *direction* (momentum) and *scale* (second-moment normalization). Keeping one sum of the second moment per row and per column, plus 4-bit momentum for the hottest 10% of rows, recovers nearly all of the damage.
- A per-row predictive model built on this view correctly predicted — before running experiments — how much keeping different rows' momentum helps, and the same analysis transfers to Muon and Adafactor optimizers.
- **HalfBit**: stores only these statistics on a GPU of another host at 0.46 bits/parameter (no CPU memory), and rebuilds the lost shard after failure.

## Technical Approach

The authors decompose what optimizer state contributes to an update: momentum carries direction, second moments carry per-element scale. Rather than replicating full precision state, HalfBit keeps coarse-grained statistics — row/column sums of second moments capture scale structure at near-zero cost, and 4-bit momentum on the highest-activity rows captures where direction matters most. Because these statistics are tiny, they can live on a *different host's GPU*, so the failure that destroys the primary shard does not destroy the backup.

## Results (reference figures)

| Metric | Value |
|--------|-------|
| Lag knee in redundancy curve | Between 0.05 and 0.5 bits/parameter |
| HalfBit storage | 0.46 bits/parameter = 1/209 of a full copy, on another host's GPU |
| Lag per failure (HalfBit, no rollback) | 2–3 steps |
| Lag per failure (checkpointing every 200 steps, average) | ~100 steps of rollback |
| Per-step overhead (8B model, H100s) | Estimated 0.04%–0.16% |
| CPU memory cost | None |

## Relevance to Our Domain

For GPU cluster operators running long training jobs, this reframes fault-tolerance budgeting: instead of choosing between painful rollback and expensive full replication, a sub-bit-per-parameter statistical backup on a peer host converts most single-GPU failures into 2–3 step pauses. It pairs naturally with the KB's coverage of checkpoint-coordinated scheduling (CheckCo) and sharded data parallelism (SS-HSDP), where optimizer-state placement is a first-class design variable.

## References

- Paper: https://arxiv.org/abs/2612.00416
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.00416
- Authors: Ziyang Lin, Zixuan Sun (published 2026-11-30)
