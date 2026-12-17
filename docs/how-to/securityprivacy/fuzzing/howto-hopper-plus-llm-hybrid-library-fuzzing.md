---
title: Hopper++ — LLM-Driven Hybrid Library Fuzzing (How-to)
diataxis: How-to Guide
domain: security-privacy
topic: fuzzing
source: arXiv
source_url: https://arxiv.org/abs/2612.26650
date: '2026-12-17'
keywords:
- knowledge-base
- fuzzing
- security-privacy
- how-to
---
# Hopper++ — LLM-Driven Hybrid Library Fuzzing (How-to)

## Overview
Hopper++ shows how to make API-sequence fuzzing of libraries dramatically more effective by combining two complementary engines: an interpreter-driven, coverage-guided explorer over domain-specific-language (DSL) programs, and an LLM that continuously injects semantic knowledge about the API into that exploration. Over 17 libraries, it achieved an **81.59% branch-coverage gain over baseline Hopper** in 24-hour campaigns and found 10 new bugs (9 confirmed upstream).

## Problem Statement
Library fuzzing success depends on jointly exploring API call *sequences* and argument *values* — most library behaviors are reachable only through specific call orders. Pure coverage-guided exploration of that space is blind and inefficient; pure LLM harness generation is semantically smart but lacks coverage feedback. Neither alone is enough.

## How-to: Run LLM-Guided Hybrid Library Fuzzing
1. **Model the API surface as a DSL**: encode each library's API interactions (functions, argument types, valid orderings, resource lifetimes) as programs in a domain-specific language executed through an interpreter — this is the substrate both engines operate on.
2. **Boot the coverage-guided explorer**: run the interpreter-based explorer with runtime coverage feedback as the baseline search loop.
3. **Close the loop with LLM guidance**: feed the LLM (a) coverage feedback highlighting *underexplored* APIs and (b) the most effective existing DSL examples; ask it to generate new DSL programs targeting those gaps. This is continuous guidance, not one-shot harness generation.
4. **Prioritize underexplored APIs**: use coverage deltas to steer both mutation and LLM prompting toward API functions with low branch coverage.
5. **Campaign and triage**: run 24-hour campaigns per library, deduplicate crashes, verify against upstream builds, and report confirmed bugs (Hopper++ reported 10, with 9 upstream-confirmed).

## Technical Approach
The novelty is *hybridization*: interpretative coverage-guided exploration supplies search pressure and feedback; the LLM supplies semantic priors (which call sequences are meaningful for this API) that pure mutational fuzzing cannot infer. Coverage-targeted prompting and example-conditioned DSL generation keep the LLM productive rather than generating plausible-but-shallow harnesses.

The paper's motivation (from the abstract): prior **LLM harness-generation** work showed LLMs can use API semantic knowledge to construct meaningful call sequences — Hopper++ ports that insight into the *sequence-exploration* loop itself, rather than using the LLM only to write one-shot harnesses. Concretely, the LLM is steered by two inputs: coverage feedback identifying **underexplored APIs**, and the **most effective existing DSL examples** as few-shot conditioners for new program generation.

## Results
- +81.59% branch coverage vs Hopper over 17 libraries in 24 h campaigns.
- 10 new bugs found; 9 confirmed by upstream developers.

## Provenance
- **Authors**: Hanyu Wang, Yunlong Lyu, Peng Chen, Hao Chen. Submitted 2026-12-16 (v1), arXiv cs.CR.
- Direct successor of **Hopper** (interpreter-driven, coverage-guided DSL fuzzing of library APIs) — Hopper++ keeps Hopper's exploration substrate untouched and adds the continuous LLM guidance loop on top, which is why the gain is measured against Hopper itself rather than classic harness-based fuzzers.

## Relevance to Our Domain
- A template for **DevSecOps fuzzing pipelines** that want LLM leverage without giving up coverage guarantees — the hybrid pattern (coverage engine + semantic oracle) generalizes to protocol parsers and syscall surfaces.
- Actionable recipe for security teams fuzzing OSS C libraries: DSL encoding + LLM-guided program synthesis beats both classic harness writing and pure LLM harness generation.
- Cross-links: LLM-assisted vulnerability discovery claim maps, coverage-guided fuzzing fundamentals.

## References
- Paper: https://arxiv.org/abs/2612.26650 (DOI: https://doi.org/10.48550/arXiv.2612.26650; HTML full text: https://arxiv.org/html/2612.26650v1)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.26650?fields=title,citationCount,year
