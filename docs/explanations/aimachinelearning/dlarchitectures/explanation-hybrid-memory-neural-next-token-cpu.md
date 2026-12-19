---
title: 'Accuracy Within a Millisecond: Hybrid Memory-Based + Neural Next-Token Prediction
  on One CPU Core'
diataxis: Explanation
domain: ai-machine-learning
topic: dl-architectures
source: HackerNews
source_url: https://arxiv.org/abs/2612.28930
date: 2026-12-19
keywords:
- knowledge-base
- dl-architectures
- ai-machine-learning
- explanations
---
# Accuracy Within a Millisecond: Hybrid Memory-Based + Neural Next-Token Prediction on One CPU Core

![[hybrid-memory-neural-next-token-pipeline.excalidraw]]

## The question

How accurate can a **next-token predictor** be when it is allowed **at most ~1 ms per token on a single CPU core**? Van den Bosch (arXiv 2612.28930, Dec 2026, CC-BY-4.0) answers with a hybrid: two explicit **non-parametric memories** plus a **very small neural computation** — instead of running a full transformer every step.

## Architecture

The hybrid combines three components per predicted token:

1. **Decision tree over the four preceding tokens** — a learned n-gram memory that proposes continuations from raw context.
2. **Nearest-neighbour search over 83.7 million hidden states** of a frozen 14-million-parameter transformer, where each stored hidden state is paired with the token that followed it in the training text. The query is the current hidden state; the neighbours vote with their following tokens.
3. **The transformer's output layer (unembedding) is applied only to the few dozen candidate tokens** the two memories propose — never the full vocabulary softmax.

The neural network is frozen throughout; only the decision tree and the candidate-screening logic are fitted. Per-token cost is dominated by the tree lookup and the ANN query, not by matrix multiplications.

## Measured results (single core, end-to-end)

| System | Accuracy | Time / token | Energy / token |
| --- | --- | --- | --- |
| **Hybrid (tree + kNN + tiny softmax)** | **0.333** | **0.76 ms** | **48 mJ** |
| Same 14M transformer, plain LM | 0.251 | 1.19 ms | 74 mJ |
| Transformer 5× larger (~70M) | 0.295 | 7.8 ms | — |
| Plain model + trained screening model on output layer | 0.247 | 0.42 ms | — |
| Hybrid on larger encoder (relaxed budget) | 0.351 | 1.6 ms | — |
| Hybrid on larger encoder (relaxed budget) | 0.366 | 4.5 ms | — |

Three lessons stand out:

- **The hybrid beats a 5× larger transformer while being ~10× faster** — memory buys accuracy that parameters would have to compute.
- **Screening ≠ hybrid.** A trained screening model that just restricts the output layer is the *fastest* option (0.42 ms) but **cannot exceed the plain model's accuracy** (0.247 vs 0.251): pruning candidates never *adds* knowledge, while the memories contribute statistics the frozen encoder lacks.
- **Every hybrid beats its own encoder** — more accurate, faster, and cheaper in energy than the same-size plain model, and the advantage persists when the millisecond budget is relaxed (0.366 @ 4.5 ms).

## Scaling behaviour and limits

- **Accuracy grows steadily with the amount of text stored in the memories, while time per token stays flat** — ANN and tree lookup cost is roughly logarithmic in datastore size, so corpus growth is nearly free at inference time (a sharp contrast with scaling parameters).
- **The gain is next-token-prediction-specific.** On benchmarks of grammatical knowledge and textual inference, the hybrid's scores simply *follow its encoder* — memorized continuation statistics do not transfer to tasks requiring understanding beyond local prediction. Report limits, not just the headline 0.333.

## Why it matters (engineering takeaways)

- For **edge / CPU-only / energy-budgeted deployment**, non-parametric memory + restricted output layer is a serious alternative to shrinking the neural model: at 48 mJ/token it is ~35 % cheaper in energy than the plain 14M model.
- The design sits in the lineage of **kNN-LM** (interpolating a datastore over transformer hidden states) and **prompt-cache / Infini-gram-style exact-match memories**; the novelty here is the hard 1 ms single-core budget, the decision-tree n-gram channel on top, and reporting accuracy *and* time *and* energy jointly. *(Context added by editor; the paper's abstract does not cite this lineage explicitly.)*
- Practical pattern to reuse: **retrieve candidates cheaply, let the neural component only rank them.** Anywhere your vocabulary softmax dominates latency (large-vocab seq2seq, ASR rescoring, constrained decoding), candidate restriction plus an external datastore is worth benchmarking before reaching for a bigger GPU.

## References

- Paper: [Accuracy within a Millisecond: Hybrid Memory-Based and Neural Next-Token Prediction on One CPU Core — arXiv 2612.28930](https://arxiv.org/abs/2612.28930)
- Full PDF: [arXiv PDF 2612.28930](https://arxiv.org/pdf/2612.28930)
- HN discussion: [Next-token prediction in 0.76 ms on a single CPU core (HackerNews frontpage, 2026-12-18)](https://news.ycombinator.com/)
