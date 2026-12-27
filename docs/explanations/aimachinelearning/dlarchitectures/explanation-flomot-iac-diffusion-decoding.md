---
title: Continuous Diffusion Language Models Can Beat GPTs on Intelligence Tasks
diataxis: Explanation
domain: ai-machine-learning
topic: dl-architectures
source: arXiv
source_url: https://arxiv.org/abs/2612.40371
date: 2026-12-24
keywords:
- knowledge-base
- dl-architectures
- ai-machine-learning
- explanations
---
# Continuous Diffusion Language Models Can Beat GPTs on Intelligence Tasks

## Overview
Continuous diffusion language models generate a block of tokens by jointly denoising continuous representations rather than emitting one token at a time. This paper introduces FloMoT, a double-stream architecture with a causal prefix encoder and a dedicated block denoiser, together with Intrinsic Adaptive Commitment (IAC), a decoding rule that commits only a confident leading prefix.

## Problem Statement
Committing an entire block can force uncertain tail tokens into the accepted context and propagate errors. A fixed commit stride does not adapt to varying difficulty, while adding an autoregressive verifier can make it difficult to attribute accuracy to the diffusion model or to the verifier. The paper therefore studies verifier-free decoding driven by the denoising trajectory itself.

## Key Contribution
- FloMoT pairs causal prefix encoding with joint denoising of the next token block.
- IAC uses final-step and recent-step confidence to choose a contiguous prefix to commit, then regenerates the remaining suffix.
- The same model can also serve as a drafter for speculative decoding.

## Technical Approach
For each candidate token, IAC examines negative log-likelihood at the final denoising step and averaged over the last five conditional steps. It commits the longest contiguous prefix satisfying the thresholds τ_final = 0.02 and τ_mean = 0.05; if no prefix is confident, it emits the first token of the current proposal so generation still advances. The intelligence-task configuration uses block width B = 16 and K = 10 denoising evaluations. The speculative-decoding experiments use B = 64.

## Results
- Without next-token verification, FloMoT + IAC achieves 52.44% pass@1 on HumanEval and 78.85% accuracy on GSM8K, compared with 50.61% and 78.01% for the matched Qwen-SFT autoregressive baseline.
- Replacing fixed-block commitment with IAC improves the same FloMoT checkpoint by 12.2 points on HumanEval and 6.9 points on GSM8K.
- Under strict greedy verification, the B = 64 drafter averages 15.97 and 13.98 accepted draft tokens per proposal on HumanEval and GSM8K; under top-p verification with single-token repair, the averages are 28.33 and 25.78.
- The controlled comparison uses the same Qwen3-0.6B initialization, instruction data, and 120,000 updates, although the dual-branch architecture has different trainable capacity from the baseline.

## Evaluation scope

The arXiv record lists **Yujian Chen, Hao Jiang, Mingzhi Zhang, Yimeng Chen, Guang Cheng, Weijian Luo, and Tianyang Hu**, submitted on 24 December 2026. Keep the verifier-free HumanEval/GSM8K results separate from the speculative-decoding acceptance-length results: the latter use the model's retained NTP head, with top-p verification plus single-token repair in one configuration. They should not be combined into a single end-to-end speedup claim.

## Relevance to Our Domain
This note fits diffusion-language-model architectures and efficient decoding. It complements the KB’s CDLM-Solver note and distinguishes an architecture improvement from a sampling-only improvement.

## References
- Paper: https://arxiv.org/abs/2612.40371
- DOI: https://doi.org/10.48550/arXiv.2612.40371
- HTML: https://arxiv.org/html/2612.40371
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.40371?fields=title,citationCount,year (lookup unavailable during this run)
