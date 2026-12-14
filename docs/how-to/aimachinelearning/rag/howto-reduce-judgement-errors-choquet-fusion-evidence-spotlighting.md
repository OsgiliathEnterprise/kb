---
title: How to Cut Judgement Errors in Domain-Specific RAG QA (Top-K Tuning, Spotlighting,
  Choquet Fusion)
diataxis: How-to Guide
domain: ai-machine-learning
topic: rag
source: arXiv
source_url: https://arxiv.org/abs/2612.17191
date: 2026-12-14
keywords:
- knowledge-base
- rag
- ai-machine-learning
- how-to
---
# How to Cut Judgement Errors in Domain-Specific RAG QA (Top-K Tuning, Spotlighting, Choquet Fusion)

## Overview
In domain-specific question answering over a fixed corpus (regulations, product manuals, clinical guidelines), retrieval quality is only half the story. The authors decompose end-to-end QA failure into **retrieval errors** (the right evidence never reached the prompt) and **judgement errors** (the evidence was present but the reader model failed to use it correctly), and show that in their setting most failures fall in the second bucket. The fix is a stack of three *interpretable, model-agnostic* mechanisms that leave both the retriever and the language model untouched: calibrate retrieval depth, spotlight question-relevant parts of each candidate, and fuse multi-aspect evidence scores with a Choquet integral instead of naive averaging. Follow this recipe when your RAG system retrieves plausibly but still answers wrong.

## When to Use This
- Your RAG pipeline answers incorrectly even when the correct passage demonstrably appears in context.
- You need auditable, per-mechanism contributions rather than an end-to-end fine-tune.
- You cannot retrain or fine-tune the underlying LLM (license, cost, latency).

## Procedure
1. **Separate the two error types first.** For a sample of failures, inject gold evidence manually. Failures that vanish with gold evidence are retrieval errors; the rest are judgement errors. Skip straight to step 4 if judgement errors dominate.
2. **Tune Top-K per domain.** Do not inherit K=5 or K=10 by default: sweep retrieval depth against a small labeled set — too-low K starves the reader, too-high K drowns it in distractors, and the optimum is corpus-specific.
3. **Apply question-gated evidence spotlighting.** For each retrieved candidate, score and emphasize only the spans relevant to the current question (per-candidate, question-conditioned), so the reader attends to the decision-relevant fragment rather than the whole chunk.
4. **Fuse multi-aspect evidence with a Choquet integral.** When each candidate is scored on several aspects (relevance, coverage, reliability, …), combine them with a Choquet integral — a non-additive aggregation that lets aspects interact — *parameterized by a multi-additive Choquet capacity learned from few labeled examples*. This captures synergy between aspects (two mediocre aspects agreeing can outweigh one strong aspect alone) that weighted averaging cannot.
5. **Re-audit by decomposition.** Re-measure retrieval vs judgement errors after each mechanism so every component earns its place.

## Why These Three Mechanisms
All three are chosen for *interpretability* and *model-agnosticism*: Top-K is a single visible dial; spotlighting shows exactly which spans the system trusted; the Choquet capacity has explicit interaction parameters you can inspect. The paper's motivating observation is that under naive fusion, evidence that was retrieved correctly still fails to be used correctly — the aggregation step, not the retriever, is where domain QA breaks.

## Pitfalls
- Jumping to fine-tuning before proving the failures are judgement errors — you may be paying to fix a retrieval-depth bug.
- Additive score fusion that cancels complementary aspects; check whether a few labeled examples support a capacity-learned fusion instead.
- Global spotlighting (same emphasis regardless of question) — the gating on the question is the point.

## References
- Paper: https://arxiv.org/abs/2612.17191 (arXiv:2612.17191, cs.CL/cs.AI, submitted 2026-12-10)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.17191
- Related in KB: explanations/aimachinelearning/rag (retrieval diagnostics), how-to/aimachinelearning/rag
