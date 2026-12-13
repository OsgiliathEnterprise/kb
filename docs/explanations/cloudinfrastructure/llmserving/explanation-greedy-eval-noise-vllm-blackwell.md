---
title: 'Where Greedy Evaluation Noise Comes From: Request Order, Compile Cache, Device,
  and Server State in vLLM on Blackwell GPUs'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: Where Greedy Evaluation Noise Comes From: Request Order, Compile Cache,
  Device, (arXiv:2612.01085)'
source_url: https://arxiv.org/abs/2612.01085
date: 2026-12-02
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# Where Greedy Evaluation Noise Comes From: Request Order, Compile Cache, Device, and Server State in vLLM on Blackwell GPUs

## Overview

Temperature-zero ("greedy") model evaluation is widely treated as repeatable — run the same prompt twice and you get the same answer. This paper shows that assumption breaks down badly for Qwen3 models served by vLLM on NVIDIA Blackwell hardware, and it decomposes *where* the irreproducibility actually comes from: which device, in what request order, with what compile-cache state, and through which serving path.

## Problem Statement

Benchmark numbers are only comparable if reruns agree. The paper's exploratory study found that an identical greedy rerun inside the *same server process* reproduced only 32.0% of MMLU-Pro outputs byte-for-byte (verdicts still agreed on 91.7%, but with a rerun standard error of ~0.4 points at n=6,016 and 1.9 at n=250). Secondary traps also contribute: output budgets truncated a fifth to a quarter of answers, and an IFEval checker in lm-evaluation-harness re-draws missing arguments from Python's global random generator — so even the grader is non-deterministic.

## Key Contribution

- A preregistered noise-decomposition study (Qwen3-4B-Instruct-2507, 2,244 items, vLLM offline engine with fixed scheduler caps, four Blackwell GPUs) that isolates each source of greedy-evaluation variance.
- Identification of dynamic batching in the HTTP serving path as the dominant noise source for server-based evaluation.
- Concrete checks that catch each individual noise source, plus a warning that any single-point "noise floor" measurement understates what readers will actually encounter.

## Technical Approach

The preregistered study varied one factor at a time:

1. **Warm restart, same request order** — flipped 0–0.013% of graded answers on a GB300, an RTX PRO 6000, and a GB10, but 2.7% on a consumer RTX 5080.
2. **Moving between GPUs** — flipped 3.8–5.0% (confirmatory pair: excess 3.9 points, 95% CI 2.9–5.0).
3. **Shuffling request order** — descriptively flipped 3.7–4.6%.
4. **Compiling from an empty cache** — up to 4.7%.

Batch-invariant mode made the three devices that share one tuned-kernel table (RTX PRO 6000, GB10, RTX 5080) byte-identical within and across devices — but GB300 outputs still depended on compile-cache state and matched no other GPU. A serving-path screen then located most of the exploratory study's noise in dynamic batching: fresh HTTP servers at concurrency 96 disagreed on 4.7–6.1% of graded answers, while the offline engine — and the same server at concurrency one — reproduced every text.

## Results

- Same-process rerun agreement (byte-for-byte): 32.0%; verdict agreement 91.7%.
- Cross-GPU answer flips: 3.8–5.0% under greedy decoding.
- Concurrency-96 HTTP serving: 4.7–6.1% disagreement on graded answers; concurrency 1: zero.

## Relevance to Our Domain

Any LLM-serving evaluation, regression gate, or A/B comparison built on "greedy = deterministic" is measuring noise as well as signal — especially on Blackwell GPUs where kernel compilation and batch scheduling interact with outputs. The paper's per-source checks (fixed order, fixed device, warm compile cache, concurrency 1 or batch-invariant mode for byte-exactness) are directly applicable to how we validate serving configurations and benchmark results in this KB.

## References

- Paper: https://arxiv.org/abs/2612.01085
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.01085
