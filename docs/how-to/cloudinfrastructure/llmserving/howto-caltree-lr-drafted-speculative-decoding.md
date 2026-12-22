---
title: 'Frequencies Rank, Probabilities Allocate: Calibrated Draft Trees for Drafter-Free
  Speculative Decoding'
diataxis: How-to Guide
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: Frequencies Rank, Probabilities Allocate: Calibrated Draft Trees for
  Drafter-Free Speculative Decoding (arXiv:2612.31111)'
source_url: https://arxiv.org/abs/2612.31111
date: 2026-12-22
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- how-to
---
# Frequencies Rank, Probabilities Allocate: Calibrated Draft Trees for Drafter-Free Speculative Decoding

**Authors:** Chenyu Wang , Yi Liu , Baoqing Li , Min Tu

## Overview

Drafter-free speculative decoding can use n-gram frequencies to rank continuations correctly while still allocating the draft budget poorly. This paper proves a condition under which a monotone transformation of edge scores preserves best-first allocation, then introduces **CalTree-LR**, a 29-parameter model that predicts acceptance from retrieval and request-local features. CalTree-LR is trained from annotation-free replays of target outputs and aims to allocate drafting capacity using calibrated probabilities rather than rankings alone.

## Problem Statement

- Correct sibling rankings do not guarantee a good draft tree: even perfect rankings can lose a factor of $K$ in expected accepted draft tokens.
- Errors in conditional acceptance probabilities along root paths contribute to this loss.
- A fixed ranking heuristic can therefore spend the verification budget on continuations with the wrong expected value.

## Key Contribution

- A theoretical result: a continuous, strictly increasing map of edge scores preserves best-first allocation on all trees **if and only if** it is a power map.
- **CalTree-LR**, a 29-parameter acceptance model using retrieval and request-local features.
- Training from **annotation-free replays** of target outputs.
- Evaluation of cross-target and cross-domain transfer, including a Qwen2.5-7B scorer applied unchanged to four other targets and a chat-fitted scorer transferred to code.

## Technical Approach

1. Rank possible continuations from prompt, prior output or datastore features.
2. Estimate conditional acceptance probabilities with CalTree-LR instead of relying on frequency ranks alone.
3. Fit the 29-parameter model on annotation-free replays of target outputs.
4. Allocate the draft budget across the tree using the calibrated probabilities.
5. Evaluate tokens per verification pass, serving latency and transfer to other targets and code tasks.
6. Check output equivalence explicitly: the paper notes that full-workload outputs are not always token-identical to autoregressive decoding.

## Results

- Across five targets from **1.5B to 32B**, CalTree-LR produced **2.6–6.5% more tokens per verification pass than SSSD on Spec-Bench**, and **4.5–24.5% more on copy-heavy code editing**.
- In the main SGLang tests, it outperformed SSSD in **23 of 24 paired Spec-Bench runs**, with **0.5–3.1% faster time per load**.
- On code editing, it was **2.4–4.5% faster than SSSD** and **1.2–3.1% faster than tuned discounts** in every run.
- Normalizing probabilities over retrieved siblings preserved rankings but cost **1.3–5.0 points**.
- Applying the Qwen2.5-7B scorer unchanged to four other targets changed gains by only **−0.2 to +0.2 points** relative to target-specific fits; a chat-fitted scorer also transferred to code.
- Source/depth discounts retained a median **28%** of CalTree-LR's gain on HumanEval and **18%** on CanItEdit (versus **37%** on Spec-Bench), falling below SSSD in up to **5 of 20 settings**. Discounts tuned on the same replays recovered **24–53%** of the Spec-Bench gain.
- On Spec-Bench, CalTree-LR changed throughput by **−0.3 to +1.4%** relative to discounts, which build trees at native cost.

## Relevance to Our Domain

This note belongs with the KB's speculative-decoding coverage. Its central lesson is that draft-tree quality depends on calibrated acceptance probabilities, not only on correct continuation rankings. The paper also provides an important caveat: serving efficiency gains should be accompanied by explicit output-equivalence tests.

## References

- Paper: https://arxiv.org/abs/2612.31111
- Full text: https://arxiv.org/html/2612.31111v1
- PDF: https://arxiv.org/pdf/2612.31111
- DOI: https://doi.org/10.48550/arXiv.2612.31111 — subject cs.AI.
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.31111
