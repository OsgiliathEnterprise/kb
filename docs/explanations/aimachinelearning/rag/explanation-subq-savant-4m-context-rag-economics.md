---
title: 'SubQ Savant: 4M-Token Context at $0.40 per Fill — What It Means for RAG Economics'
diataxis: Explanation
domain: ai-machine-learning
topic: rag
source: TheNewStack
source_url: https://thenewstack.io/subquadratic-savant-context-window/
date: 2026-12-03
keywords:
- knowledge-base
- rag
- ai-machine-learning
- explanations
---
# SubQ Savant: 4M-Token Context at $0.40 per Fill — What It Means for RAG Economics

Subquadratic announced general availability of **SubQ Savant** (model id `subq-savant-1.4`, via an OpenAI-compatible API with function calling and structured outputs): a reasoning model with a **4-million-token context window** that costs roughly **$0.40 to fill with uncached input**. Pricing is flat regardless of prompt length: **$0.10/M input tokens, $0.50/M output tokens, $0.01/M cached input tokens**. The claim worth taking seriously: when your corpus fits in 4M tokens, "give the model everything" can be *cheaper* than running retrieval infrastructure.

## The architecture that makes it affordable: Subquadratic Sparse Attention (SSA)

- Token selection and attention computation both **scale linearly** with sequence length; compute per token stays constant at long context lengths.
- At 4M tokens, dense grouped-query attention would need **575× more FLOPs per attention layer during prefill** than SSA.
- Attention accounts for **less than 20% of Savant's latency** across all supported context lengths — at 1M tokens, attention still dominates latency even in other sparse designs (e.g. DeepSeek's).
- The company's earlier **12M-token window remains a research result**, not a product.

## Benchmarks (company-reported)

| Benchmark | Score |
| --- | --- |
| RULER @ 4M tokens | 92.6% |
| RULER @ 128k tokens | 98% (most degradation occurs after 2M tokens) |
| LongBench V2 | 68% |
| AA-LCR (long-context reasoning) | 84.5% |
| Median TTFT, uncached | 45 s @ 4M vs 10.28 s @ 1M |

Training detail: Savant is trained **directly on multimillion-token sequences** — not by extrapolating from shorter contexts — using graph-based synthetic data generators that build documents with programmatically verifiable answers requiring cross-document evidence synthesis.

## The hallucination tradeoff (and the fix they shipped)

Savant initially got stuck in reasoning loops on ambiguous or insufficient evidence. A token-level preference-optimization pass broke the loops but **increased hallucinations** — the model sometimes stopped searching before it had enough evidence. Their fix, **competence-anchored calibration**, estimates during training (via repeated response sampling) how competent the model is at answering a given question, then combines it with preference optimization + RL that **penalizes incorrect answers more heavily than appropriate abstentions**. The launch materials do not quantify the hallucination increase or the calibration's effectiveness — treat the reliability claims accordingly.

## Why caching changes the math

At ~4M input tokens per call, 100 requests cost **~$40 without caching** but **~$4.36 with full cache hits** after the first request. Savant automatically caches the unchanged prefix of an agent's history as turns extend the context — which also means: *change something early in the context and everything after it is recomputed*. That is an economic argument against compaction/summarization mid-conversation: each edit invalidates the cache tail, while "keep everything" keeps the prefix stable.

## What this does (and doesn't) do to RAG

- **Corpus fits in 4M tokens** → full-context inference is simpler and can cost less than retrieval infrastructure. Compaction, summarization, and eviction exist because keeping everything was expensive; each throws information away *before* the model knows whether it needs it.
- **Larger corpora / high-volume simple lookups** → retrieval still makes sense. Subquadratic has not published end-to-end cost comparisons against conventional RAG pipelines, and there is no universal crossover point — it depends on corpus size and query volume.
- **Observed usage pattern:** teams use Savant as a **parallel worker orchestrated by frontier models** (e.g. Claude Opus 5.5) inside existing harnesses like Claude Code and OpenCode — long-context model as the context layer, small/fast model as the orchestrator.

## Caveats

All benchmark and pricing figures are company-reported at GA; independent RULER/LongBench verification is not yet published. The 45 s median TTFT at full window is a real latency cost for interactive use — this is a batch/agent-shaped model, not a chat-shaped one.

## References

- [4 million tokens for 40 cents — the economics of RAG just changed — The New Stack (Dec 2, 2026)](https://thenewstack.io/subquadratic-savant-context-window/)
- [SubQ Savant product page](https://subq.ai/)
- [Introducing SubQ Savant, an Ultra-Long Context Reasoning Model — Subquadratic](https://subq.ai/introducing-subq-savant)
- [Savant API docs (OpenAI-compatible, model list)](https://docs.subq.ai/using-the-api/models/)
