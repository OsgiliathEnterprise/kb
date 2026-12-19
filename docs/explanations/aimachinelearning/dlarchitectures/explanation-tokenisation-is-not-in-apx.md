---
title: Tokenisation is not in APX
diataxis: Explanation
domain: ai-machine-learning
topic: dl-architectures
source: 'arXiv: Tokenisation is not in APX (arXiv:2611.34938)'
source_url: https://arxiv.org/abs/2611.34938
date: 2026-11-28
keywords:
- knowledge-base
- dl-architectures
- ai-machine-learning
- explanations
---
# Tokenisation is not in APX

## Overview
This paper settles a foundational question that most LLM practitioners treat as an engineering nuisance: how hard is it, computationally, to find a *good* tokenizer? The authors prove that approximating the optimal tokenisation within any constant factor is intractable — the problem is not in APX, meaning no polynomial-time algorithm can guarantee a solution within a fixed multiplicative factor of the optimum (unless P = NP). This is a strictly stronger statement than NP-hardness: it rules out not just exact polynomial algorithms but the entire family of constant-factor approximation schemes.

## Problem Statement
Tokenisers such as BPE (compression objective) and unigram-LM (log-likelihood objective) are built with greedy or heuristic procedures — bottom-up merging, EM pruning — with no guarantees on how far their output can sit from the optimal tokenisation. Practitioners routinely re-tune vocabularies and observe non-trivial quality swings, but there was no formal account of whether a "provably near-best" tokenizer could ever be computed efficiently.

## Key Contributions
- Proves that direct tokenisation and bottom-up tokenisation are **not in APX** under two standard objectives — a compression objective and a unigram log-likelihood objective — over binary and larger alphabets (assuming P ≠ NP).
- Shows that even the degenerate **unary alphabet** case of direct tokenisation is APX-hard, ruling out a polynomial-time approximation scheme (PTAS) for it as well.
- Establishes a hardness boundary that covers both the greedy "merge the most frequent pair" style (bottom-up) and global segmentation (direct) formulations.

## Technical Approach
The proof strategy reduces known hard problems onto the two canonical tokenisation objectives: corpus-level compression (minimising encoded length given a vocabulary) and unigram log-likelihood (selecting a vocabulary maximising the expected log-likelihood of the corpus under a unigram model). By demonstrating APX-membership failure across alphabet sizes, the authors show the inapproximability is intrinsic to the combinatorial vocabulary-selection structure, not an artefact of large alphabets or linguistics.

## Results
- No polynomial-time constant-factor approximation exists for optimal tokenisation (both objectives, direct and bottom-up), unless P = NP.
- Unary-alphabet direct tokenisation is APX-hard → no PTAS exists for it.

## Relevance to Our Domain
This gives a theoretical justification for the empirical reality of tokenizer engineering in LLM training pipelines: heuristic tokenisers (BPE, SentencePiece, unigram) cannot be replaced by any polynomial "optimizer" with quality guarantees. When evaluating tokenizer changes — vocab size, language coverage, byte fallback — expect heuristic-local optima, and evaluate downstream quality empirically rather than trusting a proxy objective. It also frames tokenizer benchmarking as inherently approximate work.

## References
- Paper: https://arxiv.org/abs/2611.34938
- Related in vault: [[explanation-moe-context-blocked-context-selection]], tokenizer/attention architecture notes in `ai-machine-learning/dl-architectures/`
