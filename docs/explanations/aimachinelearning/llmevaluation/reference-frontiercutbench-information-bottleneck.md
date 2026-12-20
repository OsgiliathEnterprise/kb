---
title: "FrontierCutBench — Benchmarking LLM Agents Under a Controlled Information Bottleneck"
diataxis: Reference
domain: AI & Machine Learning
topic: LLM Evaluation
source: "arXiv"
source_url: "https://arxiv.org/abs/2612.29424"
arxiv_id: "2612.29424"
date: 2026-12-20
keywords:
- knowledge-base
- LLM Evaluation
- AI & Machine Learning
- reference
- agent benchmark
- information bottleneck
- agentic search
- context management
visibility: public
---

# FrontierCutBench: Agentic Search Under a Controlled Information Bottleneck

## Overview
FrontierCutBench is a **300-task agentic-search benchmark** in which every task is a multi-hop question answerable only by discovering a *bridge document* and **selecting its top-cited references**. The benchmark deliberately withholds the decisive evidence from the agent until the agent earns it, converting long-horizon search under an **information bottleneck** into a *decisive, localized* decision that can be graded exactly.

## Problem Statement
Long-horizon agent evaluation is compromised by the **reward hacking–verifier trade-off**: open-ended trajectories are hard to grade exactly, so benchmarks fall back on fuzzy judges, which agents can game. FrontierCutBench's design pins correctness to a single verifiable act — the agent must *choose* the reference document that actually supports the answer — while the 20-hop, >3,000-token-per-hop search makes the path there genuinely hard.

## Benchmark Specification

| Property | Value |
|---|---|
| Tasks | 300 (100 general + 100 code + 100 multilingual) |
| Answer format | exact match against human-gold answers |
| Search depth | 20 hops |
| Context per hop | >3,000 tokens |
| Decisive step | select top-cited references of the bridge document |
| Frontier models tested | GPT-5.4-thinking, Claude Fable 5, Gemini 3.1 Pro |
| Open-weight tested | GLM-5V-Turbo |

## Key Results
- Frontier systems **complete the search** — they locate the bridge document — but **fail to exploit it**: they do not select the correct top-cited references.
- **GPT-5.4-thinking is the only model with a measurable ability** to exploit the bridge document.
- Failure mode identified: **context loss and premature stopping**, i.e., models *guess without grounding* rather than continuing the verifiable selection step.

## Design Properties Worth Copying
1. **Bottleneck-to-decision compression**: make a long, fuzzy trajectory terminate in one exactly-checkable choice.
2. **Three domain slices** (general/code/multilingual) from one task template.
3. **Human-gold answers** eliminate verifier ambiguity entirely.
4. Failure taxonomy (search success ≠ exploitation success) gives actionable diagnosis, not just a score.

## Relevance to Our Domain
- **Agent infrastructure**: exposes a systematic weakness in current agent harnesses — retrieved evidence sitting in context but not used — directly relevant to the KB's agent context-management and tool-orchestration notes.
- **Benchmark design**: a reusable pattern for the KB's llmevaluation coverage: exact-match grading over long horizons via a designed information bottleneck.
- **Context engineering**: "context loss" as the dominant failure reinforces the case for structured evidence pinning in agent runtimes.

## References
- Paper: https://arxiv.org/abs/2612.29424
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.29424 (arXiv API metadata verified; Semantic Scholar rate-limited at run time)
- Related in KB: `explanations/aiinfrastructure/agentinfrastructure/`, `explanations/aimachinelearning/llmevaluation/`
