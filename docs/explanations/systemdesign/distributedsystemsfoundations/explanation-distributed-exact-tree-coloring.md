---
title: Optimal Distributed Exact Sampling of Colorings of Trees
diataxis: Explanation
domain: system-design
topic: distributed-systems-foundations
source: 'arXiv: Optimal Distributed Exact Sampling of Colorings of Trees (arXiv:2612.40918)'
source_url: https://arxiv.org/abs/2612.40918
date: 2026-12-27
keywords:
- knowledge-base
- distributed-systems-foundations
- system-design
- explanations
---
# Optimal Distributed Exact Sampling of Colorings of Trees

## Overview
This paper gives a distributed Las Vegas algorithm that samples a uniformly random proper q-coloring of any unrooted tree for every q≥3. Its importance is the combination of three properties: exact uniformity, applicability to unrooted trees, and a round complexity that matches a known lower bound.

## Problem Statement
Sampling graph colorings in distributed settings must reconcile correctness with communication-round cost. The previous best algorithm for arbitrary q≥3 used O(log² n) rounds and sampled exactly only for rooted trees; on unrooted trees its output was only approximately uniform. Thus, prior work did not simultaneously provide exact sampling and the desired generality.

## Key Contribution
- A **distributed Las Vegas algorithm** for exact uniform proper q-coloring.
- Support for **any unrooted tree** and every **q≥3**.
- Termination after **O(log_q n) CONGEST rounds with high probability**.
- Asymptotic optimality: the Ω(log_q n)-round lower bound of Feng, Sun, and Yin (PODC'17) applies even to approximate sampling in the stronger LOCAL model.

## Why the Result Matters
The round complexity is not merely an empirical improvement. Because it matches a lower bound that holds even in a stronger model and for an easier approximate task, the new algorithm is optimal within the stated distributed models. Exact uniformity and unrooted-tree generality also remove limitations of the earlier rooted-tree algorithm.

## Results
- Exact uniform sampling for q≥3 on arbitrary unrooted trees.
- O(log_q n) CONGEST rounds with high probability.
- Asymptotic optimality relative to the cited Ω(log_q n) lower bound.

## Relevance to Our Domain
This is a foundational distributed-systems note about the relationship among model strength (CONGEST versus LOCAL), approximation versus exact sampling, and provable round optimality. It complements operational distributed-systems notes by focusing on algorithmic guarantees rather than deployment performance.

## References
- Paper: https://arxiv.org/abs/2612.40918
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.40918 (citationCount=0 at check time)
