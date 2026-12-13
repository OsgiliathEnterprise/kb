---
title: 'The Economics of LLM-Driven Program Search: What Model, Method, and Budget
  Achieve'
diataxis: Explanation
domain: ai-machine-learning
topic: training-optimization
source: 'arXiv: The Economics of LLM-Driven Program Search: What Model, Method, and
  Budget (arXiv:2612.04951)'
source_url: https://arxiv.org/abs/2612.04951
date: 2026-12-04
keywords:
- knowledge-base
- training-optimization
- ai-machine-learning
- explanations
---
# The Economics of LLM-Driven Program Search: What Model, Method, and Budget Achieve — Technical Reference

**Authors:** Tuyen Harry Tran, Raffay Hamid. (cs.AI / cs.CL / cs.SE, December 2026)

## Overview

A controlled evaluation of the **three inputs that determine the outcome of LLM-driven program search** — the model that proposes changes, the search method that selects parents, and the compute budget — all scored in a single shared environment. The goal is to answer a question prior work couldn't: *how should a fixed budget be divided among model, method, and budget itself?*

## Problem Statement

LLM-driven program search (evolutionary code generation, automated design) has produced strong scientific and engineering results, but earlier studies vary **one input at a time** and use **different computational cost units, tasks, and scoring**. That fragmentation makes it impossible to compare methods fairly or to advise practitioners on budget allocation.

## Experimental Design

| Dimension | Coverage |
|---|---|
| Tasks | 20 tasks across 6 domains (half — including popular ones — too saturated to rank methods) |
| Search methods | 7 total: 3 open evolutionary systems + 4 simple controls |
| Models | 9 models from 3 families |
| Scoring | One shared environment, comparable cost units |

## Key Findings

1. **The computational cost unit decides which method leads.** Per attempt, an evolutionary system ranks first for Codex and Qwen — but those systems consume up to **4.3× the median net tokens**. At *equal* computational cost, no evolutionary system is clearly better than two simple controls: **Greedy** and **Parallel Greedy Search** (which build on the best program).
2. **A stronger model beats a better search method.** For Claude and Qwen, model choice achieves more than method choice; for Codex the two are about equal.
3. **Larger budgets give diminishing returns.** With Sonnet on three tasks, scaling 1,000 → 3,000 attempts tripled computational cost with no clear improvement.

## Proposed Method: SFPG

**Strong-First Parallel Greedy Search (SFPG)** hands each search chain from a strong (expensive) model to a computationally cheaper one. On held-out tasks it matches the quality of Parallel Greedy Search and the open evolutionary systems at **0.16–0.70× their computational cost** in token-rate units.

## Practical Priority Ordering

The evaluation yields an order of priority for practitioners: **model first, a simple greedy loop second, compute budget last.** For the research community it provides a more principled basis (shared environment + shared cost unit) for comparing new search approaches.

## Relevance to Our Domain

A reference for anyone spending real compute on LLM-driven program/code search or automated design: it quantifies that **model quality dominates method sophistication**, that evolutionary systems' per-attempt advantage evaporates under a token-cost lens, and that budget scaling hits diminishing returns fast. The SFPG recipe (strong model to seed, cheap model to grind) is directly actionable for cost-constrained search pipelines.

## References

- Paper: https://arxiv.org/abs/2612.04951
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.04951
