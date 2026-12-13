---
title: 'Secure-Miner: Improving Secure Code Generation for LLMs by Mining Secure Coding
  Practices'
diataxis: How-to Guide
domain: software-development
topic: ai-assisted-development
source: 'arXiv: Secure-Miner: Improving Secure Code Generation for LLMs by Mining
  Secure Coding (arXiv:2612.03700)'
source_url: https://arxiv.org/abs/2612.03700
date: 2026-12-03
keywords:
- knowledge-base
- ai-assisted-development
- software-development
- how-to
---
# Secure-Miner: Improving Secure Code Generation for LLMs by Mining Secure Coding Practices

## Overview
Most work on secure code generation for LLMs fine-tunes on *disclosed vulnerability reports* or *synthetic datasets* — both of which skew toward known, well-documented weakness classes and ignore the secure coding practices that actually emerge in day-to-day development. Secure-Miner (Li & Yang) flips the data source: it **mines secure practices observed in the wild** from open-source repositories and compiles them into a fine-tuning dataset, with particular focus on **low-resource CWEs** — weakness classes too rare to be well covered by public vulnerability disclosures. The pipeline is a three-agent system: a RegEx Agent formulates security patterns from CWE descriptions, a Verification Agent confirms which mined functions are genuinely secure, and a Refinement Agent strips external dependencies so only the core secure pattern survives into the dataset.

## Problem Statement
Two data problems limit LLM secure-code generation today:
1. **Source bias**: vulnerability reports and synthetic corpora over-represent famous CWEs; long-tail (low-resource) weaknesses get little or no training signal.
2. **Practice blindness**: real codebases contain many *correct* usages of security-relevant APIs — the positive examples that show a model what "secure" looks like in context — but nothing systematically extracts them.

## Key Contribution
- A framework to **automatically extract and leverage secure practices observed in the wild** for fine-tuning, targeting low-resource CWEs specifically.
- A three-agent mining pipeline:
  - **RegEx Agent** — dynamically formulates security-related patterns from CWE descriptions, refined through an iterative feedback loop (no hand-written regex catalog).
  - **Verification Agent** — precisely identifies *genuine* secure functions among the open-source candidates the patterns match.
  - **Refinement Agent** — simplifies external dependencies around each verified function to isolate the core secure pattern, producing a high-quality fine-tuning dataset.

## Technical Approach
The pipeline is a producer–filter–distill chain over real repositories. The RegEx Agent turns a CWE's textual description into executable search patterns and improves them iteratively (feedback from match quality), so coverage adapts to each weakness class without manual rule authoring. Candidate matches are then verified function-by-function — the Verification Agent's job is precision, because false positives in "secure" examples would teach the model insecure code as good practice. Finally, the Refinement Agent reduces each verified function to its security-relevant core by removing unrelated dependencies, so fine-tuning examples stay small, portable, and focused on the practice rather than the surrounding project.

## Results
The paper positions the contribution as a data pipeline; the reported outcome is a compiled high-quality dataset of in-the-wild secure practices for low-resource CWEs, suitable for fine-tuning LLM code generators where vulnerability-report corpora have no signal. (Quantitative generation improvements follow from downstream fine-tuning runs; see the paper for full evaluation.)

## Relevance to Our Domain
For teams fine-tuning internal code models on our own repositories, this is a concrete recipe for generating *positive* security examples at scale — the side of the data that vulnerability corpora can't provide. The iterative RegEx-from-CWE-description step is directly reusable for building internal "secure usage" extractors for the CWE classes we see most in review. It also sharpens our threat model: if low-resource CWEs are under-represented in public training data, models will be weakest exactly where our SAST rules are sparsest. Related: [[explanation-llm-agents-database-debugging-access-gap]], [[how-to-option-grpo-unseen-sdk-code-generation]].

## References
- Paper: https://arxiv.org/abs/2612.03700 (Li, Yang)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.03700
