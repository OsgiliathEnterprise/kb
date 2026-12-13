---
title: 'UnderPar: A Budget-Capped LLM Agent Harness for Lean Proof Optimization'
diataxis: How-to Guide
domain: ai-machine-learning
topic: agent-architecture
source: 'arXiv: UnderPar: A Budget-Capped LLM Agent Harness for Lean Proof Optimization
  (arXiv:2612.07926)'
source_url: https://arxiv.org/abs/2612.07926
date: 2026-12-08
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- how-to
---
# UnderPar: A Budget-Capped LLM Agent Harness for Lean Proof Optimization

## Overview
UnderPar is the authors' entry to the **closed-source track of the Lean Refactor Arena**: an agent harness that shortens Lean 4 proofs and reduces their elaboration cost while preserving statements, under a hard model budget of **USD 3 per problem** at OpenRouter list prices. Three agents using Claude Opus 5.5 propose patches; every patch must compile on every listed toolchain and improve the local score. Code: https://github.com/Xinyu-XC/underpar

## Procedure (the three harness ideas, in build order)
1. **Delta conversations.** Inside a cached conversation, later turns append *only new information* instead of restating state. Effect measured across two successive runs on the same 47 problems: the delta run used 24% more input tokens per call at about **10% lower mean input cost**, and **uncached (full-price) input fell from 5,793 to 175 tokens per call** — the cache-hit engineering is where the money is saved.
2. **Rule-based search that calls no model.** Apply eight families of text edits, keeping each only if Lean accepts it *and* the score rises. This lifts the mean score of the 47 problems from **33.2 to 39.8 before the first model call** — spend free compute before paid compute.
3. **Category-specialized agents.** Assign dedicated agents across six corpora (Strata, PhysLib, CSLib, ArkLib, LeanPool, PutnamBench) rather than one generic prompt. Recipe-variant ablation: four variants differed by at most 1.7 points in overall mean score but **up to 10.8 points in the three-problem category means** — specialization matters per-category even when the global average hides it.
4. **Gate every candidate.** A patch is accepted only if it compiles on every listed toolchain and improves the local score; this verifier-in-the-loop is what makes budget-capped autonomous search safe.

## Results
Final submission: 47 proofs from the reported run + 13 from earlier runs, each generated from its original benchmark proof under the USD 3 budget. Combined leaderboard score **84.71%** (length reduction 74.04%, heartbeat reduction 80.08%, zero-shot 100%).

## Relevance to Our Domain
A transferable template for **agentic harness economics**: prompt-cache-friendly conversation design, no-cost heuristic search ahead of LLM calls, and category-level (not just global) ablations. Applicable to any budget-capped agent workload with a machine-checkable verifier.

## References
- Paper: https://arxiv.org/abs/2612.07926
- Authors: Xinyu Guo, Zelin Zhao, Cassie S. Mitchell, Yongxin Chen
- arXiv: 2612.07926 [cs.AI], submitted 4 Dec 2026
