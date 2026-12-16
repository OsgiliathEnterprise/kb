---
title: The FIFO Queue Is in Common2
diataxis: Explanation
domain: system-design
topic: distributed-systems-foundations
source: 'arXiv: The FIFO Queue Is in Common2 (arXiv:2612.22825)'
source_url: https://arxiv.org/abs/2612.22825
date: 2026-12-16
keywords:
- knowledge-base
- distributed-systems-foundations
- system-design
- explanations
---
# FIFO Is Optimal in the Common2 Queueing Regime

## Overview
A classical open problem in queueing theory: for a single-server queue where jobs arrive with unknown, *reusable* size estimates (the **Common2** regime — a conditional distribution over job sizes that stays valid after each partial service and each estimate reuse), is Shortest-Remaining-Processing-Time (SRPT) still the optimal discipline? The paper proves it is **not**: First-In-First-Out strictly beats SRPT for *every* Common2 arrival process, and for every arrival process whose distribution differs only by permuting job sizes.

## Problem Statement
The Common2 model (Schrage; Eisenberg, Nain, Towsley 2003) captures scheduling under partial information: each job carries an estimate of its size, and after observing its first *r* units of service the remaining-size distribution is the conditional distribution given survival to *r*. Under such partial information, SRPT — optimal when sizes are known exactly (Schrage's rule) — is no longer known to be optimal, and had been conjectured so by several authors. This is a 20+ year-old open problem.

## Key Contribution
- **Theorem 1**: FIFO outperforms SRPT for all Common2 arrival processes — i.e., when estimates can be reused, serving jobs in arrival order gives lower mean response time than serving by smallest remaining estimate.
- **Theorem 2**: FIFO outperforms SRPT for every arrival process that is a size-permutation of a Common2 process (invariance under reordering the size distribution).
- **Corollary**: in the multi-class version of the problem, there exist instances where FIFO is strictly better than the *preemptive* Shortest-Expected-Remaining-Processing-Time (SERPT) policy — the natural generalization SRPT would conjecture to dominate.

## Why It Works (Intuition)
With reusable estimates, SRPT's greedy choice systematically starves jobs whose estimates were pessimistic early on; because conditioning on survival updates expectations in a way that penalizes long jobs repeatedly, SRPT's myopic ordering amplifies estimation error, while FIFO's order-independence avoids the bias. The proofs construct coupling arguments over Common2 conditional distributions rather than relying on pathwise exchange arguments that work in the full-information setting.

## Results
Pure theory — the paper's results are exact optimality/separation theorems, not simulations. No scheduling policy that orders by remaining estimate can uniformly beat FIFO across the Common2 class, closing several conjectures in the literature.

## Relevance to Our Domain
Directly applicable whenever we schedule *with predicted* rather than *known* job sizes: LLM token-length-aware request scheduling, GPU job scheduling with duration predictors, cluster batch schedulers using ML-based runtime estimates. The lesson: under reusable size estimates, naive estimate-ordered dispatch (SRPT/SERPT-style) can be provably worse than plain arrival-order dispatch — a caution against "smart" schedulers built on imperfect predictors. Cross-link: our GPU compute and resource-optimization notes on predictor-driven scheduling.

## References
- Paper: https://arxiv.org/abs/2612.22825
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.22825
