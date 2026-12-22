---
title: 'QuotaAccept: Exact and Optimal Sequential Verification for Multi-Candidate
  Speculative Decoding'
diataxis: How-to Guide
domain: cloud-infrastructure
topic: llm-serving
source: arXiv
source_url: https://arxiv.org/abs/2612.31275
date: '2026-12-22'
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- how-to
---
# QuotaAccept: Exact and Optimal Sequential Verification for Multi-Candidate Speculative Decoding

**Authors:** Zhi-Kai Chen, Mo-Han Ding, Wen-Hao Guo, De-Chuan Zhan, and Han-Jia Ye. **arXiv:** 2612.31275 (cs.AI), submitted 2026-12-18.

## Goal

Increase the probability that a multi-candidate speculative-decoding verifier accepts a draft token **without changing the target model's output distribution**. QuotaAccept is a concrete sequential-verification rule: it reserves part of each token's target probability for later checks instead of exhausting it at the first check.

## Why This Exists

In tree or multi-candidate speculative decoding, the target model verifies several possible continuations in one pass. A verifier must decide, in draw order, whether to accept a candidate or continue checking. If the first check accepts every token for which `p(y) <= q(y)`, later checks may have no target probability left to accept that token. QuotaAccept treats `p(y)` as a shared quota and allocates it across positions.

## How-to: implement the QuotaAccept verification loop

1. At a tree node with prefix `h`, let `p` be the target next-token distribution and `q` the draft distribution. Draw `b` candidates independently from `q`, retaining duplicates.
2. Compute the position-specific thresholds once for the node. The paper reduces threshold selection to a **one-dimensional root-finding problem over the fallback probability**, avoiding a multidimensional convex optimization at each prefix. If `D_j` is the expected number of tests in the suffix beginning at position `j`, and `r(y) = p(y)/q(y)`, the acceptance probability at check `j` is
   `a_j(y) = min(1, [r(y) - D_{j+1}]_+ / (D_j - D_{j+1}))`.
3. Test candidates in draw order. Follow the first accepted candidate's branch; if all checks fail, sample a fallback token from a distribution proportional to `[p(y) - D_1 q(y)]_+`.
4. Apply the same procedure at subsequent tree nodes with fresh independent randomness. The paper proves that this tree protocol preserves the target sequence distribution.
5. Validate an implementation by checking two properties separately: the emitted token/sequence distribution remains exact, and group acceptance improves relative to single-candidate and recursive-rejection-sampling baselines.

## Key Results

- QuotaAccept attains the tight upper bound on group acceptance for exact sequential verifiers, including verifiers that use the history of earlier rejections.
- In the main SpecBench evaluation across three model pairs, it accepts **6.2% to 13.8% more draft tokens per round** than SpecInfer.
- At temperature 1.0, end-to-end throughput gains over K-SEQ, the fastest baseline, are **2.77% on OLMo 2**, **2.42% on Llama 3**, and **3.89% on OPT**; verification accounts for approximately **1%** of end-to-end generation time.
- The average first-step acceptance gap to the optimal joint verifier is only **0.29 to 1.11 percentage points** in the reported evaluation.
- The paper provides code at `https://github.com/Czzzk/QuotaAccept`.

## Relevance to Our Domain

This is directly relevant to LLM serving stacks that use draft trees, SpecInfer-style verification, or other multi-candidate speculative decoding. It complements the KB's CurveK note on draft-length selection: CurveK chooses how much to draft, while QuotaAccept chooses how to verify the candidates that are drafted. The practical takeaway is to preserve exactness while reserving target probability for later checks.

## References

- Paper: https://arxiv.org/abs/2612.31275
- Full text: https://arxiv.org/html/2612.31275v1
- PDF: https://arxiv.org/pdf/2612.31275
- Code: https://github.com/Czzzk/QuotaAccept
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.31275
