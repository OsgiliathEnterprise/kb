---
title: A Single Pass Captures the Gain of Document Assessment in Retrieval-Augmented
  Generation
diataxis: Explanation
domain: ai-machine-learning
topic: rag
source: 'arXiv: A Single Pass Captures the Gain of Document Assessment in Retrieval-Augmented
  (arXiv:2611.37839)'
source_url: https://arxiv.org/abs/2611.37839
date: 2026-12-01
keywords:
- knowledge-base
- rag
- ai-machine-learning
- explanations
---
# A Single Pass Captures the Gain of Document Assessment in Retrieval-Augmented Generation

## Overview

A controlled study of how much "document assessment" — scoring retrieved candidates before generation — RAG systems actually need. The headline finding: **one assessment pass (a single relevance judgment per document) captures essentially all of the benefit**; repeated judgments, specialized assessor roles, and answer voting multiply LLM call counts without delivering reliable additional accuracy. The paper also contributes a score-entropy pilot test that recommends which recipe to validate first in a new retrieval setting where no answer labels exist.

## Problem Statement

RAG gives an LLM only a few retrieved documents, so outdated or misleading passages can displace useful evidence. Document assessment addresses this by scoring candidates before generation — but recent systems spend extra LLM calls on repeated judgments or dedicated assessor roles. With a fixed retriever and answer generator, it was unclear how much of that extra work is actually necessary versus cost overhead.

## Key Contribution

- **Matched-protocol comparison**: all assessment recipes are compared under identical questions, candidate pools, answer generator, and context budget — isolating the effect of the assessment step itself.
- **Core finding**: a single pass (e.g., one relevance judgment per document) captures the gain of assessment; repeated judgments, extra roles, and answer voting do not reliably improve results while multiplying calls.
- **Where the gain comes from**: chiefly *which documents enter the context* — selection matters more than judgment depth. The benefit is largest under tight context budgets.
- **Score-entropy pilot**: for new settings without answer labels, a cheap diagnostic that recommends which recipe to validate first; on two held-out benchmarks it picks the most accurate recipe or one nearly tied with it.

## Technical Approach

The study covers three QA regimes — conflicting-evidence, entity-ambiguous, and open-domain question answering — across five open-weight LLMs. Assessment recipes vary along three axes: number of judgment passes per document, presence of specialized assessor roles, and answer voting at generation time. Because the protocol holds everything else constant, differences in accuracy map directly to the assessment design.

## Results

- Single-pass assessment ≈ multi-pass/role/voting assessment in accuracy, at a fraction of the call cost.
- Gains concentrate in document selection; tight budgets amplify them (a wrong document costs more when the context window is small).
- The score-entropy pilot reliably shortlists the right recipe to test first on held-out benchmarks.

## Relevance to Our Domain

- Cost discipline for RAG pipelines: before adding assessor LLMs or voting, verify that a single relevance pass isn't already capturing the gain — directly relevant to our FinOps/LLM-cost coverage.
- The matched-protocol methodology (fix retriever + generator + budget, vary one axis) is a reusable template for evaluating any RAG component change.
- Pairs with our existing RAG notes on document grading and utility-based retrieval: this paper quantifies the diminishing returns of deeper assessment.

## References

- Paper: https://arxiv.org/abs/2611.37839
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.37839
