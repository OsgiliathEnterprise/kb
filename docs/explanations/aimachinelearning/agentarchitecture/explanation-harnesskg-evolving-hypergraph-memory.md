---
title: 'HarnessKG: Evolving Hypergraph External Memory for Frozen LLMs — Context Engineering
  as Search'
diataxis: Explanation
domain: ai-machine-learning
topic: agent-architecture
source: 'arXiv: HarnessKG: Evolving Hypergraph Memory for LLM Context Engineering
  (arXiv:2612.19018)'
source_url: https://arxiv.org/abs/2612.19018
date: 2026-12-11
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- explanations
---
# HarnessKG: Evolving Hypergraph External Memory for Frozen LLMs

## Overview
HarnessKG treats an LLM's **external memory as an evolvable artifact**: a knowledge *hypergraph* of label semantics, discriminative cues, confusion rules, exemplars, and error corrections is authored by a builder LLM, deterministically compiled, and improved by **evolutionary search scored by the frozen executor itself** on validation data. The result is a compact, inspectable, and *transferable* memory that lifts frozen-model accuracy within a fixed context budget.

## Problem Statement
LLM system performance depends as much on the **harness** (what gets stored, retrieved, rendered into the prompt) as on weights — yet harness/context design remains handcrafted. Prior memory systems (flat RAG, graph-RAG, ACE/MCE-style playbook optimization) either retrieve unstructured top-k content or optimize prompts/demonstrations, leaving structured memory as a search object underexplored.

## Method (three stages)
1. **Authoring**: a builder model (Claude Sonnet 5) reads the training split and emits a typed *specification* — per-label cue blocks, exemplar indices, "distinguish" rules naming confusable labels. A deterministic compiler turns the spec into a hypergraph with typed `supports_label` and `confusion_cluster` hyperedges; a normalizer caps sizes and rejects hallucinated labels. The spec is the hashable "genome".
2. **Retrieval & rendering**: deterministic, model-free. IDF-weighted lexical scoring over exemplars, label-diversity caps, plus **graph-guided traversal** to confusable siblings (one boundary exemplar + distinguishing rule each); rendering packs whole blocks in a fixed order under a character budget (~9k).
3. **Evolutionary search**: failure-driven rewrites + deterministic label-block crossover (p=0.6) between archive members with disjoint win sets; successive-halving budget gating against each candidate's parent; selection on a shrunk mean over a held-out selection fold. Leakage control separates the authoring fold (failure traces shown to the builder) from the selection fold (scores never verbalized).

## Results (frozen gpt-oss-120b executor; S2D / USPTO-50k / LawBench)
- Average test accuracy **54.0 ± 1.7** vs MCE 51.4, ACE 42.6, no-memory floor 29.3; **+11.4 pp over ACE** with all paired CIs excluding zero.
- Evolution itself matters: generation-0 memory already beats BM25 (52.0 vs 45.6 avg), and population search adds **+3.9 pp** at nearly identical injected context (McNemar p=.020).
- **Portability** is the standout: the frozen winning hypergraphs, served unchanged to a *different* executor (DeepSeek-V4-Flash), lift its average from 32.1 → **59.0** (+27.0 pp; LawBench 13.0 → 64.7) — evidence the search acquires transferable task knowledge, not model-specific prompt quirks.
- Ablations: removing memory collapses performance; the *graph structure* (vs flat serialization of identical content) contributes only on the set-valued LawBench task (+3.5 pp), not on single-label tasks — a candid limit on "hypergraph magic".

## Relevance to Our Domain
A concrete, measurable pattern for our agent-memory/context-engineering notes: keep memory **external, typed, deterministic-rendered, and validated by evidence-based selection** rather than hand-tuned. The transferability result supports treating curated memory artifacts as reusable assets across model swaps — an ops argument for memory-as-artifact in agent platforms.

## References
- Paper: https://arxiv.org/abs/2612.19018 (Viterbo Vieira, Carvalho, Aguiar)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.19018?fields=title,citationCount,year
- Related in vault: `ai-machine-learning/agent-architecture/`, `ai-machine-learning/rag/`, `ai-machine-learning/self-improving-models/`
